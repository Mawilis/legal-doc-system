/**
 * TITLE: SARS Worker Authority Boundary Certification
 * VERSION: v1.0.0-SARS-KENNEL-QUEUE-BOUNDARY-CERT
 * AUTHORITY: Synthetic worker boundary test; no Redis, SARS provider or payment execution.
 * EPITOME: Proves SARS worker stages payment handoffs only and fails closed on unconfigured operations.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/server/tests/unit/sarsFilingWorkerAuthority.test.mjs
 * CERTIFICATION / UPDATE DATE: 2026-12-25
 * CHANGELOG: v1.0.0-SARS-KENNEL-QUEUE-BOUNDARY-CERT verifies queue scheduling,
 * explicit missing reminder/penalty sources, and absence of local payment execution.
 * TENANT BOUNDARY: Synthetic tenant and correlation identifiers only.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns payment execution.
 */
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { after, test } from 'node:test';

// Imported audit/metrics services own periodic housekeeping intervals. They
// must not keep this isolated certification process alive after its tests.
const originalSetInterval = globalThis.setInterval;
globalThis.setInterval = (...args) => {
  const timer = originalSetInterval(...args);
  timer.unref?.();
  return timer;
};

const SarsFilingWorkerModule = await import('../../workers/sarsFilingWorker.js');
const { SarsFilingWorker } = SarsFilingWorkerModule.default;
after(() => {
  globalThis.setInterval = originalSetInterval;
});

test('SARS payment queue stages a handoff without registering a local executor', async () => {
  const worker = new SarsFilingWorker({ connection: { lazyConnect: true } });
  let queued = null;
  worker.queues.PAYMENT_PROCESSING = {
    async add(...args) {
      queued = args;
      return { id: 'synthetic-payment-handoff' };
    },
  };

  try {
    const result = await worker.queuePaymentProcessing({
      tenantId: 'SYNTHETIC-TENANT',
      submissionId: 'SYNTHETIC-SUBMISSION',
      amount: 100,
      correlationId: 'SYNTHETIC-CORRELATION',
    });

    assert.equal(result.id, 'synthetic-payment-handoff');
    assert.equal(queued[0], 'process-payment');
    assert.equal(queued[1].tenantId, 'SYNTHETIC-TENANT');
    assert.equal(typeof worker._initializePaymentWorker, 'undefined');
  } finally {
    worker.connection.disconnect();
  }
});

test('compliance recurrence uses a tenant-bound BullMQ Job Scheduler', async () => {
  const worker = new SarsFilingWorker({ connection: { lazyConnect: true } });
  let scheduled = null;
  worker.queues.COMPLIANCE_MONITORING = {
    async upsertJobScheduler(...args) {
      scheduled = args;
      return { key: args[0] };
    },
  };

  try {
    const result = await worker.queueComplianceMonitoring(
      'SYNTHETIC-TENANT',
      'SYNTHETIC-CORRELATION',
    );
    assert.equal(result.key, 'sars-compliance-monitoring:SYNTHETIC-TENANT');
    assert.equal(scheduled[0], 'sars-compliance-monitoring:SYNTHETIC-TENANT');
    assert.equal(scheduled[1].pattern, '0 0 * * *');
    assert.equal(scheduled[2].data.tenantId, 'SYNTHETIC-TENANT');
  } finally {
    worker.connection.disconnect();
  }
});

test('unconfigured reminder and penalty operations reject instead of reporting success', async () => {
  const worker = new SarsFilingWorker({ connection: { lazyConnect: true } });
  try {
    await assert.rejects(
      worker.queueReminder(),
      /SARS_REMINDER_DISPATCH_SOURCE_NOT_CONFIGURED/,
    );
    await assert.rejects(
      worker.queuePenaltyCalculation(),
      /SARS_PENALTY_CALCULATION_SOURCE_NOT_CONFIGURED/,
    );
  } finally {
    worker.connection.disconnect();
  }
});

test('SARS worker contains no local payment invocation or destructive queue reset', async () => {
  const source = await readFile(new URL('../../workers/sarsFilingWorker.js', import.meta.url), 'utf8');
  assert.equal(source.includes('.makePayment('), false);
  assert.equal(source.includes('.obliterate('), false);
});

/*
 * ARTIFACT VERSION: v1.0.0-SARS-KENNEL-QUEUE-BOUNDARY-CERT
 * AUTHORITY BOUNDARY: Synthetic queue and authority evidence only.
 * FAIL-CLOSED POSTURE: Missing adapters reject; no local payment invocation or queue reset is permitted.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
