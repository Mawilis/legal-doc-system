/*
 * TITLE: SARS Filing Worker — BullMQ 6 Job Scheduler Boundary
 * VERSION: v7.0.0-BULLMQ6-KENNEL-BOUNDARY
 * AUTHORITY: WILSY EOS tax-filing workflow orchestration; no payment execution authority.
 * EPITOME: Coordinates filing submission, status, assessment and tenant compliance jobs.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/server/workers/sarsFilingWorker.js
 * COLLABORATION / OWNERSHIP: WILSY EOS tax operations; Kennel EOS owns financial execution.
 * CERTIFICATION / UPDATE DATE: 2026-12-25
 * CHANGELOG: v7.0.0-BULLMQ6-KENNEL-BOUNDARY migrates compliance recurrence to
 * Job Schedulers, fixes asynchronous worker propagation, removes destructive
 * queue obliteration and removes direct payment execution from this worker.
 * COMPLIANCE ALIGNMENT: Tax Administration Act; POPIA section 19; GDPR Article 32.
 * SECURITY / PRIVACY POSTURE: Tenant context is propagated through each async worker.
 * TENANT BOUNDARY: Every filing and compliance processor uses the job's tenantId.
 * AUTHORITY BOUNDARY: Filing orchestration only; payment jobs are staged, not executed.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns payment execution and settlement.
 */
const crypto = require('crypto');
const { Queue, Worker } = require('bullmq');
const Redis = require('ioredis');
const { DateTime } = require('luxon');

const tenantContext = require('../middleware/tenantContext');
const TaxRecord = require('../models/TaxRecord');
const { createSarsService } = require('../services/sarsService');
const auditLogger = require('../utils/auditLogger');
const loggerRaw = require('../utils/logger');
const logger = loggerRaw.default || loggerRaw;

// ====================================================================
// CONSTANTS
// ====================================================================
const QUEUE_NAMES = {
  FILING_SUBMISSION: 'sars-filing-submission',
  STATUS_CHECK: 'sars-status-check',
  ASSESSMENT_RETRIEVAL: 'sars-assessment-retrieval',
  PAYMENT_PROCESSING: 'sars-payment-processing',
  COMPLIANCE_MONITORING: 'sars-compliance-monitoring',
};

const JOB_TYPES = {
  SUBMIT_FILING: 'submit-filing',
  CHECK_STATUS: 'check-status',
  RETRIEVE_ASSESSMENT: 'retrieve-assessment',
  PROCESS_PAYMENT: 'process-payment',
  MONITOR_COMPLIANCE: 'monitor-compliance',
  SEND_REMINDER: 'send-reminder',
  CALCULATE_PENALTIES: 'calculate-penalties',
  GENERATE_REPORT: 'generate-report',
};

const JOB_PRIORITIES = {
  CRITICAL: 1,
  HIGH: 2,
  MEDIUM: 3,
  LOW: 4,
  BACKGROUND: 5,
};

const DEFAULT_CONFIG = {
  connection: {
    host: process.env.REDIS_HOST || 'localhost',
    port: process.env.REDIS_PORT || 6379,
    password: process.env.REDIS_PASSWORD,
    retryStrategy: (times) => Math.min(times * 50, 2000),
    maxRetriesPerRequest: null,
  },
  defaultJobOptions: {
    attempts: 3,
    backoff: {
      type: 'exponential',
      delay: 2000,
    },
    removeOnComplete: 100,
    removeOnFail: 50,
  },
};

// ====================================================================
// SARS FILING WORKER CLASS
// ====================================================================
class SarsFilingWorker {
  constructor(config = {}) {
    this.config = {
      ...DEFAULT_CONFIG,
      ...config,
    };

    this.connection = new Redis(this.config.connection);
    this.queues = {};
    this.workers = [];
    this.sarsService = createSarsService();
    this.initialized = false;
    this.workflowId = crypto.randomUUID();
  }

  /*
   * Initialize all queues and workers
   */
  async initialize() {
    const startTime = Date.now();
    const correlationId = crypto.randomUUID();

    try {
      logger.info('Initializing SARS Filing Worker', {
        workflowId: this.workflowId,
        correlationId,
        timestamp: new Date().toISOString(),
      });

      // Initialize queues
      for (const [name, queueName] of Object.entries(QUEUE_NAMES)) {
        this.queues[name] = new Queue(queueName, {
          connection: this.connection,
          defaultJobOptions: this.config.defaultJobOptions,
        });

        logger.info(`Queue initialized: ${queueName}`, {
          workflowId: this.workflowId,
          correlationId,
        });
      }

      // Initialize workers
      this._initializeFilingWorker();
      this._initializeStatusWorker();
      this._initializeAssessmentWorker();
      this._initializeComplianceWorker();

      this.initialized = true;

      auditLogger.audit('SARS Filing Worker initialized', {
        workflowId: this.workflowId,
        correlationId,
        queues: Object.keys(this.queues).length,
        workers: this.workers.length,
        timestamp: new Date().toISOString(),
        regulatoryTags: ['TAX_ADMIN_ACT_§46', 'POPIA_§19'],
        performance: {
          initializationTime: Date.now() - startTime,
        },
      });

      logger.info('SARS Filing Worker initialized successfully', {
        workflowId: this.workflowId,
        correlationId,
        initializationTime: Date.now() - startTime,
        timestamp: new Date().toISOString(),
      });

      return {
        success: true,
        workflowId: this.workflowId,
        queues: Object.keys(this.queues).length,
        workers: this.workers.length,
        initializationTime: Date.now() - startTime,
      };
    } catch (error) {
      await Promise.allSettled(this.workers.map((worker) => worker.close()));
      await Promise.allSettled(Object.values(this.queues).map((queue) => queue.close()));
      this.workers = [];
      this.queues = {};
      this.initialized = false;
      await this.connection.quit().catch(() => {});

      logger.error('Failed to initialize SARS Filing Worker', {
        workflowId: this.workflowId,
        correlationId,
        error: error.message,
        stack: error.stack,
        timestamp: new Date().toISOString(),
      });

      throw error;
    }
  }

  /*
   * Initialize filing submission worker
   * @private
   */
  _initializeFilingWorker() {
    const worker = new Worker(
      QUEUE_NAMES.FILING_SUBMISSION,
      async (job) => {
        const { filingData, tenantId, correlationId } = job.data;

        return tenantContext.runWithTenant(tenantId, async () => {
          logger.info('Processing filing submission', {
            jobId: job.id,
            workflowId: this.workflowId,
            correlationId,
            filingType: filingData.filingType,
            taxYear: filingData.taxYear,
          });

          try {
            const result = await this.sarsService.submitFiling(filingData);

            await job.updateProgress(100);

            logger.info('Filing submission completed', {
              jobId: job.id,
              workflowId: this.workflowId,
              correlationId,
              submissionId: result.submissionId,
            });

            // Queue status check
            await this.queueStatusCheck({
              submissionId: result.submissionId,
              tenantId,
              correlationId,
            });

            return result;
          } catch (error) {
            logger.error('Filing submission failed', {
              jobId: job.id,
              workflowId: this.workflowId,
              correlationId,
              error: error.message,
            });

            // Queue retry with backoff
            throw error;
          }
        });
      },
      { connection: this.connection }
    );

    worker.on('completed', (job) => {
      logger.info(`Job ${job.id} completed successfully`);
    });

    worker.on('failed', (job, err) => {
      logger.error(`Job ${job?.id || 'unknown'} failed:`, err.message);
    });

    this.workers.push(worker);
  }

  /*
   * Initialize status check worker
   * @private
   */
  _initializeStatusWorker() {
    const worker = new Worker(
      QUEUE_NAMES.STATUS_CHECK,
      async (job) => {
        const { submissionId, tenantId, correlationId } = job.data;

        return tenantContext.runWithTenant(tenantId, async () => {
          logger.info('Checking filing status', {
            jobId: job.id,
            workflowId: this.workflowId,
            correlationId,
            submissionId,
          });

          try {
            const result = await this.sarsService.checkStatus(submissionId);

            await job.updateProgress(100);

            // If status is final, queue assessment retrieval
            if (['ACCEPTED', 'REJECTED', 'AMENDED'].includes(result.status)) {
              await this.queueAssessmentRetrieval({
                submissionId,
                tenantId,
                correlationId,
              });
            }
            // If still processing, requeue with delay
            else if (['SUBMITTED', 'PROCESSING'].includes(result.status)) {
              await this.queueStatusCheck({
                submissionId,
                tenantId,
                correlationId,
                delay: 3600000, // 1 hour
              });
            }

            return result;
          } catch (error) {
            logger.error('Status check failed', {
              jobId: job.id,
              workflowId: this.workflowId,
              correlationId,
              submissionId,
              error: error.message,
            });

            throw error;
          }
        });
      },
      { connection: this.connection }
    );

    this.workers.push(worker);
  }

  /*
   * Initialize assessment retrieval worker
   * @private
   */
  _initializeAssessmentWorker() {
    const worker = new Worker(
      QUEUE_NAMES.ASSESSMENT_RETRIEVAL,
      async (job) => {
        const { submissionId, tenantId, correlationId } = job.data;

        return tenantContext.runWithTenant(tenantId, async () => {
          logger.info('Retrieving tax assessment', {
            jobId: job.id,
            workflowId: this.workflowId,
            correlationId,
            submissionId,
          });

          try {
            const result = await this.sarsService.getAssessment(submissionId);

            await job.updateProgress(100);

            // If amount due > 0, queue payment processing
            if (result.assessment.amountDue > 0) {
              await this.queuePaymentProcessing({
                submissionId,
                amount: result.assessment.amountDue,
                tenantId,
                correlationId,
              });
            }

            return result;
          } catch (error) {
            logger.error('Assessment retrieval failed', {
              jobId: job.id,
              workflowId: this.workflowId,
              correlationId,
              submissionId,
              error: error.message,
            });

            throw error;
          }
        });
      },
      { connection: this.connection }
    );

    this.workers.push(worker);
  }

  /*
   * Initialize compliance monitoring worker
   * @private
   */
  _initializeComplianceWorker() {
    const worker = new Worker(
      QUEUE_NAMES.COMPLIANCE_MONITORING,
      async (job) => {
        const { tenantId, correlationId } = job.data;

        return tenantContext.runWithTenant(tenantId, async () => {
          logger.info('Running compliance monitoring', {
            jobId: job.id,
            workflowId: this.workflowId,
            correlationId,
            tenantId,
          });

          try {
            // Find overdue filings
            const overdueFilings = await TaxRecord.findOverdue(tenantId);

            for (const filing of overdueFilings) {
              // Send reminder
              await this.queueReminder({
                filingId: filing._id,
                tenantId,
                correlationId,
                type: 'OVERDUE_REMINDER',
              });

              // Calculate penalties
              await this.queuePenaltyCalculation({
                filingId: filing._id,
                tenantId,
                correlationId,
              });
            }

            // Find high-risk filings
            const highRiskFilings = await TaxRecord.find({
              tenantId,
              riskScore: { $gt: 70 },
            });

            for (const filing of highRiskFilings) {
              await this.queueReminder({
                filingId: filing._id,
                tenantId,
                correlationId,
                type: 'HIGH_RISK_ALERT',
              });
            }

            await job.updateProgress(100);

            return {
              overdueCount: overdueFilings.length,
              highRiskCount: highRiskFilings.length,
            };
          } catch (error) {
            logger.error('Compliance monitoring failed', {
              jobId: job.id,
              workflowId: this.workflowId,
              correlationId,
              tenantId,
              error: error.message,
            });

            throw error;
          }
        });
      },
      { connection: this.connection }
    );

    this.workers.push(worker);
  }

  // ====================================================================
  // PUBLIC QUEUE METHODS
  // ====================================================================

  /*
   * Queue a filing for submission
   */
  async queueFilingSubmission(filingData, tenantId, correlationId, options = {}) {
    return this.queues.FILING_SUBMISSION.add(
      JOB_TYPES.SUBMIT_FILING,
      { filingData, tenantId, correlationId },
      {
        priority: JOB_PRIORITIES.HIGH,
        ...options,
      }
    );
  }

  /*
   * Queue a status check
   */
  async queueStatusCheck(data, options = {}) {
    return this.queues.STATUS_CHECK.add(JOB_TYPES.CHECK_STATUS, data, {
      priority: JOB_PRIORITIES.MEDIUM,
      ...options,
    });
  }

  /*
   * Queue assessment retrieval
   */
  async queueAssessmentRetrieval(data, options = {}) {
    return this.queues.ASSESSMENT_RETRIEVAL.add(JOB_TYPES.RETRIEVE_ASSESSMENT, data, {
      priority: JOB_PRIORITIES.MEDIUM,
      ...options,
    });
  }

  /*
   * Stage a payment handoff request. No local payment worker is registered;
   * Kennel EOS must own any subsequent execution and settlement.
   */
  async queuePaymentProcessing(data, options = {}) {
    return this.queues.PAYMENT_PROCESSING.add(JOB_TYPES.PROCESS_PAYMENT, data, {
      priority: JOB_PRIORITIES.HIGH,
      ...options,
    });
  }

  /*
   * Queue compliance monitoring
   */
  async queueComplianceMonitoring(tenantId, correlationId, options = {}) {
    if (typeof tenantId !== 'string' || !tenantId.trim() || typeof correlationId !== 'string' || !correlationId.trim()) {
      throw new Error('SARS_COMPLIANCE_SCHEDULER_SCOPE_REQUIRED');
    }

    const {
      repeat: repeatOptions = {},
      jobId: _legacyJobId,
      ...jobOptions
    } = options;

    return this.queues.COMPLIANCE_MONITORING.upsertJobScheduler(
      `sars-compliance-monitoring:${tenantId}`,
      {
        pattern: '0 0 * * *',
        ...repeatOptions,
      },
      {
        name: JOB_TYPES.MONITOR_COMPLIANCE,
        data: { tenantId, correlationId },
        opts: {
          priority: JOB_PRIORITIES.BACKGROUND,
          ...jobOptions,
        },
      },
    );
  }

  /*
   * Queue a reminder
   */
  async queueReminder() {
    throw new Error('SARS_REMINDER_DISPATCH_SOURCE_NOT_CONFIGURED');
  }

  /*
   * Queue penalty calculation
   */
  async queuePenaltyCalculation() {
    throw new Error('SARS_PENALTY_CALCULATION_SOURCE_NOT_CONFIGURED');
  }

  /*
   * Get queue metrics
   */
  async getQueueMetrics() {
    const metrics = {};

    for (const [name, queue] of Object.entries(this.queues)) {
      const [waiting, active, completed, failed] = await Promise.all([
        queue.getWaitingCount(),
        queue.getActiveCount(),
        queue.getCompletedCount(),
        queue.getFailedCount(),
      ]);

      metrics[name] = {
        waiting,
        active,
        completed,
        failed,
        total: waiting + active + completed + failed,
      };
    }

    return metrics;
  }

  /*
   * Graceful shutdown
   */
  async shutdown() {
    logger.info('Shutting down SARS Filing Worker', {
      workflowId: this.workflowId,
      timestamp: new Date().toISOString(),
    });

    // Close all workers
    await Promise.all(this.workers.map((worker) => worker.close()));

    // Close all queues
    await Promise.all(Object.values(this.queues).map((queue) => queue.close()));

    // Close Redis connection
    await this.connection.quit();

    logger.info('SARS Filing Worker shut down', {
      workflowId: this.workflowId,
      timestamp: new Date().toISOString(),
    });
  }
}

// ====================================================================
// FACTORY FUNCTION
// ====================================================================
let instance = null;

function createSarsFilingWorker(config = {}) {
  if (!instance) {
    instance = new SarsFilingWorker(config);
  }
  return instance;
}

export default {
  createSarsFilingWorker,
  SarsFilingWorker,
  QUEUE_NAMES,
  JOB_TYPES,
  JOB_PRIORITIES,
};

/*
 * ARTIFACT VERSION: v7.0.0-BULLMQ6-KENNEL-BOUNDARY
 * AUTHORITY BOUNDARY: Tax filing workflow orchestration; payment execution is not owned here.
 * TENANT POSTURE: Exact job tenantId is propagated into tenant context.
 * FAIL-CLOSED POSTURE: Unconfigured reminders/penalties reject; no fake success or queue obliteration.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
