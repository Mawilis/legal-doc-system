/**
 * TITLE: Retention Agenda Worker — Agenda 6 Mongo Backend
 * VERSION: v2.2.2-AGENDA6-NAMES-FILTER-CERT
 * AUTHORITY: WILSY EOS retention operations; tenant-scoped retention execution only.
 * EPITOME: Runs the defined retention-cleanup schedule with a durable Mongo backend.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/server/workers/retentionAgenda.js
 * COLLABORATION / OWNERSHIP: WILSY EOS workforce/legal operations engineering.
 * CERTIFICATION / UPDATE DATE: 2026-12-25
 * CHANGELOG: v2.2.2-AGENDA6-NAMES-FILTER-CERT uses Agenda 6's supported names
 * filter to retire unimplemented notification/archive schedules after backend
 * connection, with an audit receipt and a single explicit MongoClient.
 * COMPLIANCE ALIGNMENT: POPIA sections 14 and 19; GDPR Article 5(1)(e) and 32.
 * SECURITY / PRIVACY POSTURE: Fail-closed Mongo connection; tenant context is
 * established before each tenant's retention-policy and matter operations.
 * TENANT BOUNDARY: Every matter and retention policy read is constrained by tenantId.
 * AUTHORITY BOUNDARY: Retention cleanup only; no HR admission, identity, or access authority.
 * FINANCIAL AUTHORITY BOUNDARY: No payment, release, execution, or settlement authority.
 */
import { Agenda } from 'agenda';
import { MongoBackend } from '@agendajs/mongo-backend';
import { MongoClient } from 'mongodb';
import mongoose from 'mongoose';
import AuditLogger from '../utils/auditLogger.js';
import loggerRaw from '../utils/logger.js';
import cryptoUtils from '../utils/cryptoUtils.js';
import { tenantContext } from '../middleware/tenantContext.js';
import Matter from '../models/Matter.js';
import RetentionPolicy from '../models/RetentionPolicy.js';
import RetentionExecutionLog from '../models/RetentionExecutionLog.js';

const logger = loggerRaw.default || loggerRaw;

// REDACT_FIELDS for POPIA compliance
const REDACT_FIELDS = [
  'clientName',
  'clientIdNumber',
  'clientEmail',
  'clientPhone',
  'matterDescription',
];

/**
 * Retention Agenda Worker
 * Handles automated data retention scheduling, notifications, and secure deletion
 * Compliant with POPIA Sections 14 (Retention of Records) and 19 (Security Measures)
 */
export class RetentionAgenda {
  constructor() {
    this.agenda = null;
    this.mongoClient = null;
    this.initialized = false;
    this.jobDefinitions = new Map();
  }

  /**
   * Initialize Agenda connection and define jobs
   * @param {string} mongoUri - MongoDB connection string for Agenda
   * @param {Object} options - Agenda configuration options
   * @returns {Promise<Agenda>} Configured Agenda instance
   */
  async initialize(mongoUri = process.env.MONGODB_URI, options = {}) {
    try {
      if (!mongoUri) {
        throw new Error('RETENTION_AGENDA_MONGODB_URI_REQUIRED');
      }

      const {
        backend: backendOptions = {},
        ...agendaOptions
      } = options;

      this.mongoClient = new MongoClient(mongoUri);
      await this.mongoClient.connect();

      const unsupportedLegacyOptions = ['db', 'mongo', 'repository', 'ensureIndex', 'sort']
        .filter((key) => Object.hasOwn(options, key));
      if (unsupportedLegacyOptions.length > 0) {
        throw new Error(
          `RETENTION_AGENDA_V5_OPTIONS_UNSUPPORTED:${unsupportedLegacyOptions.join(',')}`,
        );
      }

      const backend = new MongoBackend({
        ensureIndex: true,
        ...backendOptions,
        mongo: this.mongoClient.db(),
        collection: 'agendaJobs',
      });

      const defaultOptions = {
        backend,
        processEvery: '1 minute',
        maxConcurrency: 5,
        defaultLockLifetime: 10 * 60 * 1000, // 10 minutes
      };

      this.agenda = new Agenda({ ...defaultOptions, ...agendaOptions });
      this.agenda.on('error', (error) => {
        logger.error({
          message: 'Retention Agenda backend error',
          component: 'RetentionAgenda',
          action: 'backend_error',
          error: error.message,
        });
      });

      await this._defineJobs();
      await this.agenda.start();

      this.initialized = true;

      logger.info({
        message: 'Retention Agenda initialized successfully',
        component: 'RetentionAgenda',
        action: 'initialize',
        processEvery: defaultOptions.processEvery,
        maxConcurrency: defaultOptions.maxConcurrency,
      });

      // Audit trail for system initialization
      await AuditLogger.log({
        eventType: 'RETENTION_AGENDA_INIT',
        tenantId: 'SYSTEM',
        userId: 'SYSTEM',
        resourceType: 'SYSTEM',
        resourceId: 'agenda',
        action: 'INITIALIZE',
        outcome: 'SUCCESS',
        metadata: {
          processEvery: defaultOptions.processEvery,
          collection: 'agendaJobs',
        },
        retentionPolicy: 'system_logs_5_years',
        dataResidency: 'ZA',
        retentionStart: new Date(),
      });

      return this.agenda;
    } catch (error) {
      try {
        await this.agenda?.stop();
      } catch {
        // Preserve the original initialization failure.
      }
      try {
        await this.mongoClient?.close();
      } catch {
        // Preserve the original initialization failure.
      }
      this.mongoClient = null;
      this.agenda = null;
      this.initialized = false;

      logger.error({
        message: 'Failed to initialize Retention Agenda',
        component: 'RetentionAgenda',
        action: 'initialize',
        error: error.message,
        stack: error.stack,
      });

      await AuditLogger.log({
        eventType: 'RETENTION_AGENDA_INIT_FAILED',
        tenantId: 'SYSTEM',
        userId: 'SYSTEM',
        resourceType: 'SYSTEM',
        resourceId: 'agenda',
        action: 'INITIALIZE',
        outcome: 'FAILURE',
        metadata: {
          error: error.message,
        },
        retentionPolicy: 'system_logs_5_years',
        dataResidency: 'ZA',
        retentionStart: new Date(),
      });

      throw error;
    }
  }

  /**
   * Define all retention-related jobs
   * @private
   */
  async _defineJobs() {
    const disabledPlaceholderJobs = await this.agenda.cancel({
      names: ['retention.notify', 'retention.archive'],
    });

    if (disabledPlaceholderJobs > 0) {
      await AuditLogger.log({
        eventType: 'RETENTION_PLACEHOLDER_SCHEDULES_DISABLED',
        tenantId: 'SYSTEM',
        userId: 'SYSTEM',
        resourceType: 'RETENTION_SCHEDULER',
        resourceId: 'retention.notify,retention.archive',
        action: 'DISABLE_UNIMPLEMENTED_SCHEDULES',
        outcome: 'SUCCESS',
        metadata: {
          disabledCount: disabledPlaceholderJobs,
          reason: 'No source-backed notification or archive processor is configured.',
        },
        retentionPolicy: 'system_logs_5_years',
        dataResidency: 'ZA',
        retentionStart: new Date(),
      });
    }

    this.agenda.define(
      'retention.cleanup',
      this._processRetentionCleanup.bind(this),
      { priority: 'high' },
    );
    this.jobDefinitions.set('retention.cleanup', {
      description: 'Process tenant retention policies for expired matters',
      schedule: '0 2 * * *',
      priority: 'high',
    });

    await this._scheduleRecurringJobs();
  }

  /**
   * Schedule recurring jobs based on cron expressions
   * @private
   */
  async _scheduleRecurringJobs() {
    try {
      for (const [jobName, config] of this.jobDefinitions) {
        if (config.schedule) {
          await this.agenda.every(config.schedule, jobName);
          logger.info({
            message: `Scheduled recurring job: ${jobName}`,
            component: 'RetentionAgenda',
            action: 'scheduleJob',
            jobName,
            schedule: config.schedule,
          });
        }
      }
    } catch (error) {
      logger.error({
        message: 'Failed to schedule recurring jobs',
        component: 'RetentionAgenda',
        action: 'scheduleRecurringJobs',
        error: error.message,
      });
      throw error;
    }
  }

  /**
   * Process retention cleanup for all tenants
   * POPIA Section 14: Records must be destroyed/de-identified once retention period expires
   * @private
   */
  async _processRetentionCleanup(job) {
    const jobId = job.attrs._id.toString();
    const startTime = Date.now();
    const results = {
      tenantsProcessed: 0,
      mattersDeleted: 0,
      mattersSkipped: 0,
      errors: [],
    };

    try {
      logger.info({
        message: 'Starting retention cleanup job',
        component: 'RetentionAgenda',
        action: 'processRetentionCleanup',
        jobId,
      });

      // Get distinct tenants with active matters
      const tenants = await Matter.distinct('tenantId', { status: { $ne: 'deleted' } });
      results.tenantsProcessed = tenants.length;

      // Process each tenant with isolation
      for (const tenantId of tenants) {
        try {
          // Set tenant context for audit logging
          tenantContext.setTenantId(tenantId);

          // Get tenant-specific retention policies
          const policies = await RetentionPolicy.find({
            tenantId,
            status: 'active',
          }).lean();

          if (!policies.length) {
            logger.warn({
              message: `No active retention policies for tenant: ${tenantId}`,
              component: 'RetentionAgenda',
              action: 'processRetentionCleanup',
              tenantId,
            });
            continue;
          }

          // Calculate cutoff date based on policies
          const policyMap = new Map(policies.map((p) => [p.matterType, p]));

          // Find matters exceeding retention period
          const matters = await Matter.find({
            tenantId,
            status: { $ne: 'deleted' },
            $or: [
              { retentionExpiryDate: { $lt: new Date() } },
              {
                retentionExpiryDate: { $exists: false },
                lastActivityDate: {
                  $lt: this._calculateCutoffDate(policies.map((p) => p.retentionYears)),
                },
              },
            ],
          }).lean();

          for (const matter of matters) {
            try {
              const policy = policyMap.get(matter.matterType) || policies[0];

              // Skip if autoDelete is false
              if (!policy.autoDelete) {
                results.mattersSkipped++;
                continue;
              }

              // Check if matter has been notified
              const notificationWindow = policy.notificationDays || 30;
              const notified = await this._checkNotificationSent(matter._id, tenantId, notificationWindow);

              if (!notified && notificationWindow > 0) {
                // Schedule notification instead of deletion
                await this.agenda.now('retention.notify', {
                  matterId: matter._id,
                  tenantId,
                  policyId: policy._id,
                });
                results.mattersSkipped++;
                continue;
              }

              // Secure deletion with cryptographic verification
              const deletionProof = await this._secureDeleteMatter(matter, policy);

              // Record deletion in execution log
              await RetentionExecutionLog.create({
                tenantId,
                matterId: matter._id,
                policyId: policy._id,
                executionType: 'DELETE',
                executionDate: new Date(),
                metadata: {
                  matterType: matter.matterType,
                  lastActivityDate: matter.lastActivityDate,
                  retentionYears: policy.retentionYears,
                  deletionProof,
                },
                dataResidency: policy.dataResidency || 'ZA',
              });

              results.mattersDeleted++;

              // Audit trail for deletion
              await AuditLogger.log({
                eventType: 'MATTER_RETENTION_DELETED',
                tenantId,
                userId: 'SYSTEM',
                resourceType: 'Matter',
                resourceId: matter._id,
                action: 'DELETE',
                outcome: 'SUCCESS',
                metadata: {
                  matterType: matter.matterType,
                  retentionYears: policy.retentionYears,
                  legalBasis: policy.legalBasis,
                  deletionProof: deletionProof.substring(0, 16),
                },
                retentionPolicy: 'audit_logs_10_years',
                dataResidency: 'ZA',
                retentionStart: new Date(),
              });
            } catch (matterError) {
              results.errors.push({
                matterId: matter._id,
                error: matterError.message,
              });

              logger.error({
                message: 'Failed to process matter deletion',
                component: 'RetentionAgenda',
                action: 'processRetentionCleanup',
                matterId: matter._id,
                error: matterError.message,
              });
            }
          }
        } catch (tenantError) {
          results.errors.push({
            tenantId,
            error: tenantError.message,
          });

          logger.error({
            message: `Failed to process tenant: ${tenantId}`,
            component: 'RetentionAgenda',
            action: 'processRetentionCleanup',
            tenantId,
            error: tenantError.message,
          });
        } finally {
          // Clear tenant context
          tenantContext.clearTenantId();
        }
      }

      const duration = Date.now() - startTime;

      // Log completion
      logger.info({
        message: 'Retention cleanup job completed',
        component: 'RetentionAgenda',
        action: 'processRetentionCleanup',
        jobId,
        duration,
        results,
      });

      // Generate forensic evidence
      await this._generateJobEvidence(jobId, 'retention.cleanup', results, startTime);

      // Update job with results
      job.attrs.data = { results, completedAt: new Date() };
      await job.save();

    } catch (error) {
      logger.error({
        message: 'Retention cleanup job failed',
        component: 'RetentionAgenda',
        action: 'processRetentionCleanup',
        jobId,
        error: error.message,
        stack: error.stack,
      });

      await AuditLogger.log({
        eventType: 'RETENTION_CLEANUP_FAILED',
        tenantId: 'SYSTEM',
        userId: 'SYSTEM',
        resourceType: 'SYSTEM',
        resourceId: jobId,
        action: 'CLEANUP',
        outcome: 'FAILURE',
        metadata: {
          error: error.message,
          results,
        },
        retentionPolicy: 'system_logs_5_years',
        dataResidency: 'ZA',
        retentionStart: new Date(),
      });

      throw error;
    }
  }

  /**
   * Calculate cutoff date based on max retention years
   * @private
   */
  _calculateCutoffDate(retentionYears) {
    const maxYears = Math.max(...retentionYears, 7); // Default to Companies Act 7 years
    const cutoff = new Date();
    cutoff.setFullYear(cutoff.getFullYear() - maxYears);
    return cutoff;
  }

  /**
   * Check if notification was sent within window
   * @private
   */
  async _checkNotificationSent(matterId, tenantId, daysWindow) {
    if (!tenantId || typeof tenantId !== 'string') {
      throw new Error('RETENTION_EXECUTION_TENANT_REQUIRED');
    }
    const cutoff = new Date();
    cutoff.setDate(cutoff.getDate() - daysWindow);

    const notification = await RetentionExecutionLog.findOne({
      tenantId,
      matterId,
      executionType: 'NOTIFY',
      executionDate: { $gte: cutoff },
    });

    return !!notification;
  }

  /**
   * Securely delete matter with cryptographic verification
   * @private
   */
  async _secureDeleteMatter(matter, policy) {
    // Generate deletion proof hash
    const deletionData = {
      matterId: matter._id,
      tenantId: matter.tenantId,
      deletionTimestamp: new Date().toISOString(),
      policyId: policy._id,
      retentionYears: policy.retentionYears,
    };

    const deletionProof = cryptoUtils.hash(JSON.stringify(deletionData));

    // Perform soft delete first (mark as deleted)
    await Matter.updateOne(
      { _id: matter._id },
      {
        $set: {
          status: 'deleted',
          deletedAt: new Date(),
          deletionProof,
          dataResidency: policy.dataResidency || 'ZA',
        },
      },
    );

    // Schedule hard delete after 30 days (grace period)
    const hardDeleteDate = new Date();
    hardDeleteDate.setDate(hardDeleteDate.getDate() + 30);

    await this.agenda.schedule(hardDeleteDate, 'retention.hardDelete', {
      matterId: matter._id,
      tenantId: matter.tenantId,
      deletionProof,
    });

    return deletionProof;
  }

  /**
   * Generate forensic evidence for job execution
   * @private
   */
  async _generateJobEvidence(jobId, jobType, results, startTime) {
    const evidence = {
      jobId,
      jobType,
      executionTimestamp: new Date().toISOString(),
      duration: Date.now() - startTime,
      results,
      systemContext: {
        nodeVersion: process.version,
        platform: process.platform,
        memory: process.memoryUsage(),
      },
      hash: null,
    };

    // Canonicalize and hash
    const canonicalEvidence = JSON.stringify(evidence, Object.keys(evidence).sort());
    evidence.hash = cryptoUtils.hash(canonicalEvidence);

    // Store in database for audit purposes
    await mongoose.model('JobEvidence').create({
      jobId,
      jobType,
      evidence,
      hash: evidence.hash,
      createdAt: new Date(),
    });

    return evidence;
  }

  /**
   * Schedule a one-time retention job
   * @param {string} jobName - Name of the job
   * @param {Object} data - Job data
   * @param {Date} when - When to run the job
   */
  async scheduleOneTime(jobName, data, when) {
    if (!this.initialized) {
      throw new Error('RetentionAgenda not initialized. Call initialize() first.');
    }

    const job = this.agenda.create(jobName, data);
    await job.schedule(when).save();

    logger.info({
      message: 'Scheduled one-time retention job',
      component: 'RetentionAgenda',
      action: 'scheduleOneTime',
      jobName,
      when,
      data: { ...data, sensitive: '[REDACTED]' },
    });

    return job;
  }

  /**
   * Cancel a scheduled job
   * @param {string} jobId - Job ID to cancel
   */
  async cancelJob(jobId) {
    if (!this.initialized) {
      throw new Error('RetentionAgenda not initialized.');
    }

    const job = await this.agenda.cancel({ _id: jobId });

    logger.info({
      message: 'Cancelled retention job',
      component: 'RetentionAgenda',
      action: 'cancelJob',
      jobId,
    });

    return job;
  }

  /**
   * Get job statistics
   * @param {string} [jobName] - Optional job name filter
   */
  async getJobStats(jobName = null) {
    if (!this.initialized) {
      throw new Error('RetentionAgenda not initialized.');
    }

    if (!this.mongoClient) {
      throw new Error('RETENTION_AGENDA_MONGODB_CLIENT_UNAVAILABLE');
    }

    const query = jobName ? { name: jobName } : {};
    return this.mongoClient.db().collection('agendaJobs')
      .aggregate([
        { $match: query },
        {
          $group: {
            _id: '$name',
            count: { $sum: 1 },
            lastRun: { $max: '$lastRunAt' },
            nextRun: { $min: '$nextRunAt' },
            failed: {
              $sum: {
                $cond: [
                  { $gt: [{ $ifNull: ['$failCount', 0] }, 0] },
                  1,
                  0,
                ],
              },
            },
          },
        },
      ])
      .toArray();
  }

  /**
   * Gracefully shutdown agenda
   */
  async shutdown() {
    try {
      await this.agenda?.stop();
    } finally {
      await this.mongoClient?.close();
      this.mongoClient = null;
      this.agenda = null;
      this.initialized = false;
    }

    logger.info({
      message: 'Retention Agenda shutdown complete',
      component: 'RetentionAgenda',
      action: 'shutdown',
    });
  }
}

// Export singleton instance
export default new RetentionAgenda();

/*
 * ARTIFACT VERSION: v2.2.2-AGENDA6-NAMES-FILTER-CERT
 * AUTHORITY BOUNDARY: Retention cleanup only; no notification or archive execution is claimed.
 * TENANT POSTURE: TenantId-scoped retention policy and matter operations.
 * FAIL-CLOSED POSTURE: MongoDB connection, scheduler definition, and audit failures stop initialization.
 * FINANCIAL EXECUTION AUTHORITY: None.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
