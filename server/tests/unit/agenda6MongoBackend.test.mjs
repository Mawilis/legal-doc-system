/**
 * TITLE: Agenda 6 Mongo Backend Certification
 * VERSION: v1.0.0-AGENDA6-MONGO-BACKEND-CERT
 * AUTHORITY: Synthetic MongoDB certification only; no customer records or retention deletion.
 * EPITOME: Proves the Agenda 6 backend, cleanup schedule persistence and Mongo readback.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/server/tests/unit/agenda6MongoBackend.test.mjs
 * CERTIFICATION / UPDATE DATE: 2026-12-25
 * CHANGELOG: v1.0.0-AGENDA6-MONGO-BACKEND-CERT starts the migrated retention
 * scheduler against an isolated Mongo database and verifies persisted job statistics.
 * TENANT BOUNDARY: Synthetic database only.
 * FINANCIAL AUTHORITY BOUNDARY: None.
 */
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { MongoClient } from 'mongodb';
import { RetentionAgenda } from '../../workers/retentionAgenda.js';

test('Agenda 6 MongoBackend persists and reads the sole implemented retention schedule', async () => {
  const uri = process.env.MONGODB_URI || 'mongodb://127.0.0.1:27017/wilsy_agenda_cert';
  const cleanupClient = new MongoClient(uri);
  await cleanupClient.connect();
  await cleanupClient.db().dropDatabase();
  await cleanupClient.close();

  const retention = new RetentionAgenda();
  try {
    const initialized = await retention.initialize(uri, { processEvery: '10 seconds' });
    assert.equal(initialized.success, true);
    assert.equal(retention.initialized, true);

    const stats = await retention.getJobStats('retention.cleanup');
    assert.equal(stats.length, 1);
    assert.equal(stats[0]._id, 'retention.cleanup');
    assert.equal(stats[0].count, 1);
    assert.equal(stats[0].failed, 0);

    const jobs = await retention.mongoClient.db().collection('agendaJobs')
      .find({ name: { $in: ['retention.notify', 'retention.archive'] } })
      .toArray();
    assert.equal(jobs.length, 0);
  } finally {
    await retention.shutdown();
    const finalClient = new MongoClient(uri);
    await finalClient.connect();
    await finalClient.db().dropDatabase();
    await finalClient.close();
  }
});

/*
 * ARTIFACT VERSION: v1.0.0-AGENDA6-MONGO-BACKEND-CERT
 * AUTHORITY BOUNDARY: Synthetic scheduler persistence/readback evidence only.
 * FAIL-CLOSED POSTURE: Initialization, persistence, statistics and shutdown must all succeed.
 * FINANCIAL EXECUTION AUTHORITY: None.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
