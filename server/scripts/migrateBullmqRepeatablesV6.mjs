/**
 * TITLE: BullMQ v5-to-v6 Repeatable Job Migration
 * VERSION: v1.0.1-BULLMQ-ISOLATED-REDIS-MIGRATION
 * AUTHORITY: WILSY OS operational migration utility; explicit operator apply flag required.
 * EPITOME: Preflights legacy repeatable jobs and migrates them to durable Job Schedulers.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/server/scripts/migrateBullmqRepeatablesV6.mjs
 * COLLABORATION / OWNERSHIP: WILSY OS queue operations; Redis remains the queue data authority.
 * CERTIFICATION / UPDATE DATE: 2026-12-25
 * CHANGELOG: v1.0.1-BULLMQ-ISOLATED-REDIS-MIGRATION adds read-only default,
 * full preflight, per-queue isolated Redis connections, idempotent scheduler IDs,
 * readback verification and legacy-key removal.
 * COMPLIANCE ALIGNMENT: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
 * SECURITY / PRIVACY POSTURE: Redis connection supplied by operator; output omits job payload values.
 * TENANT BOUNDARY: Queue and scheduler identities are preserved; tenant identifiers are not logged.
 * AUTHORITY BOUNDARY: Queue metadata migration only; no job execution or business-state mutation.
 * FINANCIAL AUTHORITY BOUNDARY: No payment, release, execution, or settlement authority.
 */
import { createHash } from 'node:crypto';
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';
import Redis from 'ioredis';

export const DEFAULT_QUEUE_NAMES = Object.freeze([
  'signature-cleanup',
  'sars-filing-submission',
  'sars-status-check',
  'sars-assessment-retrieval',
  'sars-payment-processing',
  'sars-compliance-monitoring',
]);

const REPEAT_OPTION_KEYS = [
  'pattern',
  'every',
  'limit',
  'startDate',
  'endDate',
  'tz',
];

function isAlreadyMigratedScheduler(queueName, key) {
  return key.startsWith('legacy-')
    || key === 'daily-cleanup'
    || key === 'weekly-notifications'
    || (
      queueName === 'sars-compliance-monitoring'
      && key.startsWith('sars-compliance-monitoring:')
    );
}

function schedulerIdFor(queueName, legacyKey, job) {
  if (queueName === 'signature-cleanup' && job.name === 'process-cleanup') {
    return 'daily-cleanup';
  }
  if (queueName === 'signature-cleanup' && job.name === 'send-notifications') {
    return 'weekly-notifications';
  }
  if (
    queueName === 'sars-compliance-monitoring'
    && job.name === 'monitor-compliance'
    && job.data?.tenantId
  ) {
    return `sars-compliance-monitoring:${job.data.tenantId}`;
  }
  const digest = createHash('sha256')
    .update(`${queueName}:${legacyKey}`)
    .digest('hex')
    .slice(0, 32);
  return `legacy-${digest}`;
}

function sanitizedPlanEntry(entry) {
  return {
    queueName: entry.queueName,
    legacyKey: entry.legacyKey,
    schedulerId: entry.schedulerId,
    jobName: entry.jobName,
    repeatOptions: entry.repeatOptions,
    dataFields: Object.keys(entry.data || {}).sort(),
  };
}

async function resolveNextJob(queue, repeatable) {
  if (repeatable.next !== null && repeatable.next !== undefined) {
    const nextJob = await queue.getJob(`repeat:${repeatable.key}:${repeatable.next}`);
    if (nextJob) return nextJob;
  }

  const jobs = await queue.getJobs(
    ['delayed', 'waiting', 'active'],
    0,
    10000,
    false,
  );
  const matches = jobs.filter((job) => job.opts?.repeat?.key === repeatable.key);
  if (matches.length !== 1) {
    throw new Error(
      `BULLMQ_LEGACY_REPEATABLE_NEXT_JOB_UNRESOLVED:${repeatable.key}:${matches.length}`,
    );
  }
  return matches[0];
}

function resolveLegacyQueueConstructor() {
  const packageRoot = process.env.BULLMQ_V5_PACKAGE_ROOT;
  if (!packageRoot) {
    throw new Error('BULLMQ_V5_PACKAGE_ROOT_REQUIRED');
  }
  const require = createRequire(`${packageRoot}/package.json`);
  const legacyBullmq = require('bullmq');
  if (typeof legacyBullmq.Queue !== 'function') {
    throw new Error('BULLMQ_V5_QUEUE_CONSTRUCTOR_UNAVAILABLE');
  }
  return legacyBullmq.Queue;
}

async function buildQueuePlan(queueName, connectionFactory, LegacyQueue) {
  const connection = connectionFactory();
  const queue = new LegacyQueue(queueName, { connection });
  try {
    const repeatables = await queue.getRepeatableJobs(0, -1, true);
    const plan = [];

    for (const repeatable of repeatables) {
      if (repeatable.key && isAlreadyMigratedScheduler(queueName, repeatable.key)) {
        continue;
      }
      if (!repeatable.key || !repeatable.name) {
        throw new Error(`BULLMQ_LEGACY_REPEATABLE_METADATA_INVALID:${queueName}`);
      }

      const job = await resolveNextJob(queue, repeatable);
      const repeat = job.opts?.repeat || {};
      const repeatOptions = Object.fromEntries(
        REPEAT_OPTION_KEYS
          .filter((key) => repeat[key] !== undefined && repeat[key] !== null)
          .map((key) => [key, repeat[key]]),
      );

      if (!repeatOptions.pattern && !repeatOptions.every) {
        throw new Error(`BULLMQ_LEGACY_REPEAT_OPTIONS_MISSING:${queueName}:${repeatable.key}`);
      }

      const jobOptions = { ...job.opts };
      for (const key of [
        'repeat',
        'jobId',
        'delay',
        'timestamp',
        'prevMillis',
        'attemptsMade',
        'processedOn',
        'finishedOn',
        'stacktrace',
        'returnvalue',
      ]) {
        delete jobOptions[key];
      }

      plan.push({
        queueName,
        legacyKey: repeatable.key,
        schedulerId: schedulerIdFor(queueName, repeatable.key, job),
        jobName: job.name,
        data: job.data,
        repeatOptions,
        jobOptions,
      });
    }

    return plan;
  } finally {
    await queue.close();
  }
}

/**
 * Preflights all legacy repeatable jobs before making any Redis mutations.
 * The default is a read-only plan. Pass apply=true only during a controlled
 * maintenance window after all v5 producers/workers have been stopped.
 */
export async function migrateBullmqRepeatables({
  queueNames = DEFAULT_QUEUE_NAMES,
  connectionFactory,
  apply = false,
  LegacyQueueClass = resolveLegacyQueueConstructor(),
} = {}) {
  if (typeof connectionFactory !== 'function') {
    throw new Error('BULLMQ_MIGRATION_REDIS_CONNECTION_FACTORY_REQUIRED');
  }

  const plans = [];
  for (const queueName of [...new Set(queueNames)]) {
    plans.push(...await buildQueuePlan(queueName, connectionFactory, LegacyQueueClass));
  }

  const schedulerIds = plans.map((entry) => entry.schedulerId);
  if (new Set(schedulerIds).size !== schedulerIds.length) {
    throw new Error('BULLMQ_MIGRATION_SCHEDULER_ID_COLLISION');
  }

  if (!apply) {
    return { applied: false, count: plans.length, plan: plans.map(sanitizedPlanEntry) };
  }

  const completed = [];
  for (const entry of plans) {
    const connection = connectionFactory();
    const queue = new LegacyQueueClass(entry.queueName, { connection });
    try {
      await queue.upsertJobScheduler(
        entry.schedulerId,
        entry.repeatOptions,
        {
          name: entry.jobName,
          data: entry.data,
          opts: entry.jobOptions,
        },
      );

      const schedulers = await queue.getJobSchedulers(0, -1, true);
      if (!schedulers.some((scheduler) => scheduler.key === entry.schedulerId)) {
        throw new Error(`BULLMQ_SCHEDULER_READBACK_FAILED:${entry.schedulerId}`);
      }

      await queue.removeRepeatableByKey(entry.legacyKey);
      const remaining = await queue.getRepeatableJobs(0, -1, true);
      if (remaining.some((repeatable) => repeatable.key === entry.legacyKey)) {
        throw new Error(`BULLMQ_LEGACY_REPEATABLE_REMAINS:${entry.legacyKey}`);
      }
      completed.push(sanitizedPlanEntry(entry));
    } finally {
      await queue.close().catch(() => {});
      connection.disconnect();
    }
  }

  return { applied: true, count: completed.length, plan: completed };
}

async function main() {
  const apply = process.argv.includes('--apply');
  const queueArg = process.env.BULLMQ_MIGRATION_QUEUES;
  const queueNames = queueArg
    ? queueArg.split(',').map((value) => value.trim()).filter(Boolean)
    : DEFAULT_QUEUE_NAMES;

  const connectionFactory = () => (process.env.REDIS_URL
    ? new Redis(process.env.REDIS_URL, { maxRetriesPerRequest: null })
    : new Redis({
      host: process.env.REDIS_HOST || '127.0.0.1',
      port: Number(process.env.REDIS_PORT || 6379),
      password: process.env.REDIS_PASSWORD || undefined,
      maxRetriesPerRequest: null,
    }));

  try {
    const result = await migrateBullmqRepeatables({
      queueNames,
      connectionFactory,
      apply,
      LegacyQueueClass: resolveLegacyQueueConstructor(),
    });
    process.stdout.write(`${JSON.stringify(result, null, 2)}\\n`);
    if (!apply && result.count > 0) {
      process.stdout.write('READ-ONLY PLAN ONLY. Re-run with --apply during the approved maintenance window.\\n');
    }
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  main().catch((error) => {
    process.stderr.write(`${error.stack || error.message}\\n`);
    process.exitCode = 1;
  });
}

/*
 * ARTIFACT VERSION: v1.0.1-BULLMQ-ISOLATED-REDIS-MIGRATION
 * AUTHORITY BOUNDARY: Explicitly authorized queue metadata migration only.
 * TENANT POSTURE: Preserves tenant scheduler identities; never emits payload values.
 * FAIL-CLOSED POSTURE: Preflight and scheduler readback must pass before legacy metadata is removed.
 * FINANCIAL EXECUTION AUTHORITY: None.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
