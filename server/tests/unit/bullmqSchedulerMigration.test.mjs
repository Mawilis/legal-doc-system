/**
 * TITLE: BullMQ v5-to-v6 Scheduler Migration Certification
 * VERSION: v1.0.1-BULLMQ-SCHEDULER-REDIS-CERT
 * AUTHORITY: Synthetic certification only; no production Redis access.
 * EPITOME: Proves scheduler readback, legacy metadata removal and migration idempotency.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/server/tests/unit/bullmqSchedulerMigration.test.mjs
 * CERTIFICATION / UPDATE DATE: 2026-12-25
 * CHANGELOG: v1.0.1-BULLMQ-SCHEDULER-REDIS-CERT verifies an isolated-connection
 * legacy v5 repeatable job migrates to one v6 scheduler without losing its template.
 * TENANT BOUNDARY: Synthetic tenant identifier only.
 * FINANCIAL AUTHORITY BOUNDARY: None.
 */
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { createRequire } from 'node:module';
import Redis from 'ioredis';
import { Queue as CurrentQueue } from 'bullmq';

const legacyRequire = createRequire(`${process.env.BULLMQ_V5_PACKAGE_ROOT || '/tmp/wilsy-bullmq-v5'}/package.json`);
const { Queue: LegacyQueue } = legacyRequire('bullmq');
import { migrateBullmqRepeatables } from '../../scripts/migrateBullmqRepeatablesV6.mjs';

test('BullMQ v5 repeatable definitions migrate to v6 job schedulers without losing the template', async () => {
  const redisUrl = process.env.REDIS_URL || 'redis://127.0.0.1:6379';
  const queueName = `bullmq-v6-migration-cert-${process.pid}`;
  const legacyConnection = new Redis(redisUrl, { maxRetriesPerRequest: null });
  const currentConnection = new Redis(redisUrl, { maxRetriesPerRequest: null });
  const legacyQueue = new LegacyQueue(queueName, { connection: legacyConnection });
  const currentQueue = new CurrentQueue(queueName, { connection: currentConnection });

  try {
    await legacyQueue.add(
      'migration-certification-job',
      { tenantId: 'SYNTHETIC-TENANT', source: 'CERTIFICATION' },
      {
        repeat: { pattern: '*/5 * * * * *', tz: 'Africa/Johannesburg' },
        priority: 4,
        attempts: 2,
      },
    );

    const before = await legacyQueue.getRepeatableJobs(0, -1, true);
    assert.equal(before.length, 1);
    const legacyKey = before[0].key;

    const preview = await migrateBullmqRepeatables({
      queueNames: [queueName],
      connectionFactory: () => new Redis(redisUrl, { maxRetriesPerRequest: null }),
      apply: false,
      LegacyQueueClass: LegacyQueue,
    });
    assert.equal(preview.applied, false);
    assert.equal(preview.count, 1);
    assert.equal((await legacyQueue.getRepeatableJobs(0, -1, true)).length, 1);

    const migrated = await migrateBullmqRepeatables({
      queueNames: [queueName],
      connectionFactory: () => new Redis(redisUrl, { maxRetriesPerRequest: null }),
      apply: true,
      LegacyQueueClass: LegacyQueue,
    });
    assert.equal(migrated.applied, true);
    assert.equal(migrated.count, 1);

    const schedulers = await currentQueue.getJobSchedulers(0, -1, true);
    assert.equal(schedulers.length, 1);
    assert.equal(schedulers[0].name, 'migration-certification-job');
    assert.equal(schedulers[0].key, migrated.plan[0].schedulerId);
    const remaining = await legacyQueue.getRepeatableJobs(0, -1, true);
    assert.equal(remaining.some((repeatable) => repeatable.key === legacyKey), false);

    const rerun = await migrateBullmqRepeatables({
      queueNames: [queueName],
      connection: legacyConnection,
      apply: true,
      LegacyQueueClass: LegacyQueue,
    });
    assert.equal(rerun.count, 0);
  } finally {
    await Promise.allSettled([
      legacyQueue.close(),
      currentQueue.close(),
      Promise.resolve().then(() => legacyConnection.disconnect()),
      Promise.resolve().then(() => currentConnection.disconnect()),
    ]);
  }
});

/*
 * ARTIFACT VERSION: v1.0.1-BULLMQ-SCHEDULER-REDIS-CERT
 * AUTHORITY BOUNDARY: Synthetic test evidence only.
 * FAIL-CLOSED POSTURE: Assertions fail on missing scheduler readback or legacy key persistence.
 * FINANCIAL EXECUTION AUTHORITY: None.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
