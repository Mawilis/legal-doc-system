/**
 * TITLE: Winston MongoDB Driver Compatibility Certification
 * VERSION: v1.0.0-WINSTON-MONGODB7-COMPAT-CERT
 * AUTHORITY: Synthetic logging transport certification; no customer or production audit records.
 * EPITOME: Proves the Winston MongoDB transport writes and reads back through MongoDB driver 7.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/server/tests/unit/winstonMongoDriverCompatibility.test.mjs
 * CERTIFICATION / UPDATE DATE: 2026-12-25
 * CHANGELOG: v1.0.0-WINSTON-MONGODB7-COMPAT-CERT exercises the pinned
 * winston-mongodb transport against the shared patched MongoDB 7 driver.
 * TENANT BOUNDARY: Synthetic tenant metadata only.
 * FINANCIAL AUTHORITY BOUNDARY: None.
 */
import assert from 'node:assert/strict';
import { test } from 'node:test';
import winston from 'winston';
import { MongoClient } from 'mongodb';
import { MongoDB } from 'winston-mongodb';

test('Winston MongoDB transport writes and reads back using MongoDB driver 7', async () => {
  const uri = process.env.MONGODB_URI || 'mongodb://127.0.0.1:27017/wilsy_agenda_cert';
  const collectionName = 'winston_mongodb_driver_compat_cert';
  const client = new MongoClient(uri);
  await client.connect();
  await client.db().dropCollection(collectionName).catch(() => {});
  await client.close();

  const transport = new MongoDB({
    level: 'info',
    db: uri,
    collection: collectionName,
    metaKey: 'meta',
  });
  const logger = winston.createLogger({ transports: [transport] });

  try {
    const logged = new Promise((resolve, reject) => {
      const timeout = setTimeout(() => reject(new Error('WINSTON_MONGODB_WRITE_TIMEOUT')), 10000);
      transport.once('logged', (info) => {
        clearTimeout(timeout);
        resolve(info);
      });
      transport.once('error', (error) => {
        clearTimeout(timeout);
        reject(error);
      });
    });

    logger.info('synthetic-winston-mongodb-driver-compat', {
      meta: { tenantId: 'SYNTHETIC-TENANT', source: 'CERTIFICATION' },
    });
    await logged;
    logger.close();

    const verifyClient = new MongoClient(uri);
    await verifyClient.connect();
    try {
      const document = await verifyClient.db().collection(collectionName)
        .findOne({ message: 'synthetic-winston-mongodb-driver-compat' });
      assert.ok(document);
      assert.equal(document.meta.tenantId, 'SYNTHETIC-TENANT');
    } finally {
      await verifyClient.db().dropCollection(collectionName).catch(() => {});
      await verifyClient.close();
    }
  } finally {
    logger.close();
  }
});

/*
 * ARTIFACT VERSION: v1.0.0-WINSTON-MONGODB7-COMPAT-CERT
 * AUTHORITY BOUNDARY: Synthetic logger transport evidence only.
 * FAIL-CLOSED POSTURE: Transport error, write timeout or missing Mongo readback fails certification.
 * FINANCIAL EXECUTION AUTHORITY: None.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
