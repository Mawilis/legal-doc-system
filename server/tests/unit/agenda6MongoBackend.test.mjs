/**
 * TITLE: Agenda 6 Mongo Backend Certification
 * VERSION: v1.0.2-AGENDA6-TENANT-RETENTION-CERT
 * AUTHORITY: Synthetic MongoDB certification only; no customer records or retention deletion.
 * EPITOME: Proves the Agenda 6 backend, cleanup schedule persistence and Mongo readback.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/server/tests/unit/agenda6MongoBackend.test.mjs
 * CERTIFICATION / UPDATE DATE: 2026-12-25
 * CHANGELOG: v1.0.2-AGENDA6-TENANT-RETENTION-CERT verifies tenant-scoped immutable retention evidence and fail-closed policy defaults.\n * CHANGELOG: v1.0.1-AGENDA6-PLACEHOLDER-RETIREMENT-CERT verifies Agenda 6 removes
 * unimplemented persisted schedules, records the audit receipt, and persists cleanup.
 * TENANT BOUNDARY: Synthetic database only.
 * FINANCIAL AUTHORITY BOUNDARY: None.
 */
import assert from 'node:assert/strict';
import { after, test } from 'node:test';
import { MongoClient } from 'mongodb';
import mongoose from 'mongoose';

// Audit and metrics modules schedule periodic maintenance timers. Keep those
// timers unreferenced so this isolated certification exits after assertions.
const originalSetInterval = globalThis.setInterval;
globalThis.setInterval = (...args) => {
  const timer = originalSetInterval(...args);
  timer.unref?.();
  return timer;
};

const { default: AuditLogger } = await import('../../utils/auditLogger.js');
const { RetentionAgenda } = await import('../../workers/retentionAgenda.js');
const RetentionExecutionLog = (await import('../../models/RetentionExecutionLog.js')).default;
const RetentionPolicy = (await import('../../models/RetentionPolicy.js')).default;
after(() => {
  globalThis.setInterval = originalSetInterval;
});

test('retention policy defaults remain fail-closed and match worker fields', () => {
  const policy = new RetentionPolicy({
    tenantId: 'SYNTHETIC-TENANT',
    policyName: 'Synthetic retention policy',
    matterType: 'general',
    retentionYears: 7,
    legalBasis: 'COMPANIES_ACT_24',
    createdBy: 'SYNTHETIC-CERT',
  });

  assert.equal(policy.status, 'active');
  assert.equal(policy.autoDelete, false);
  assert.equal(policy.notificationDays, 30);
  assert.equal(policy.dataResidency, 'ZA');
  assert.equal(RetentionPolicy.schema.path('autoDelete').options.default, false);
});

test('retention execution evidence is immutable and notification readback is tenant-scoped', async () => {
  const matterId = new mongoose.Types.ObjectId();
  const policyId = new mongoose.Types.ObjectId();
  const evidence = new RetentionExecutionLog({
    tenantId: 'SYNTHETIC-TENANT',
    matterId,
    policyId,
    executionType: 'NOTIFY',
    metadata: { noticeReference: 'SYNTHETIC-NOTICE' },
  });

  await evidence.validate();
  assert.match(evidence.forensicHash, /^[a-f0-9]{64}$/);
  assert.equal(RetentionExecutionLog.schema.path('tenantId').options.immutable, true);
  assert.equal(RetentionExecutionLog.schema.path('matterId').options.immutable, true);

  const originalFindOne = RetentionExecutionLog.findOne;
  let observedQuery = null;
  RetentionExecutionLog.findOne = async (query) => {
    observedQuery = query;
    return null;
  };
  try {
    const retention = new RetentionAgenda();
    const notified = await retention._checkNotificationSent(matterId, 'SYNTHETIC-TENANT', 30);
    assert.equal(notified, false);
    assert.equal(observedQuery.tenantId, 'SYNTHETIC-TENANT');
    assert.equal(observedQuery.matterId, matterId);
    assert.equal(observedQuery.executionType, 'NOTIFY');
  } finally {
    RetentionExecutionLog.findOne = originalFindOne;
  }
});

test('Agenda 6 MongoBackend persists and reads the sole implemented retention schedule', async () => {
  const uri = process.env.MONGODB_URI || 'mongodb://127.0.0.1:27017/wilsy_agenda_cert';
  const cleanupClient = new MongoClient(uri);
  await cleanupClient.connect();
  await cleanupClient.db().dropDatabase();
  await cleanupClient.db().collection('agendaJobs').insertMany([
    {
      name: 'retention.notify',
      type: 'normal',
      data: {},
      priority: 0,
      nextRunAt: new Date(Date.now() + 60_000),
      lastModifiedBy: 'SYNTHETIC-CERT',
      lockedAt: null,
      lastRunAt: null,
      failCount: 0,
    },
    {
      name: 'retention.archive',
      type: 'normal',
      data: {},
      priority: 0,
      nextRunAt: new Date(Date.now() + 60_000),
      lastModifiedBy: 'SYNTHETIC-CERT',
      lockedAt: null,
      lastRunAt: null,
      failCount: 0,
    },
  ]);
  await cleanupClient.close();

  const originalAuditLog = AuditLogger.log;
  const auditEvents = [];
  AuditLogger.log = async (event) => { auditEvents.push(event.eventType); };
  const retention = new RetentionAgenda();
  try {
    const initialized = await retention.initialize(uri, { processEvery: '10 seconds' });
    assert.equal(typeof initialized.start, 'function');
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
    assert.deepEqual(auditEvents, [
      'RETENTION_PLACEHOLDER_SCHEDULES_DISABLED',
      'RETENTION_AGENDA_INIT',
    ]);
  } finally {
    AuditLogger.log = originalAuditLog;
    await retention.shutdown();
    const finalClient = new MongoClient(uri);
    await finalClient.connect();
    await finalClient.db().dropDatabase();
    await finalClient.close();
  }
});

/*
 * ARTIFACT VERSION: v1.0.2-AGENDA6-TENANT-RETENTION-CERT
 * AUTHORITY BOUNDARY: Synthetic scheduler persistence/readback evidence only.
 * FAIL-CLOSED POSTURE: Initialization, persistence, statistics and shutdown must all succeed.
 * FINANCIAL EXECUTION AUTHORITY: None.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
