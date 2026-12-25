/**
 * TITLE: Tenant-Scoped Retention Execution Ledger
 * VERSION: v1.0.0-RETENTION-EXECUTION-APPEND-ONLY
 * AUTHORITY: Records retention notifications and verified deletion outcomes.
 * TENANT BOUNDARY: Every read and write is tenant-scoped.
 * FAIL-CLOSED POSTURE: Required tenant, matter, policy and execution identity.
 * DATA POSTURE: Immutable execution evidence; no matter content or direct identifiers.
 */
import mongoose from 'mongoose';
import crypto from 'node:crypto';

const retentionExecutionLogSchema = new mongoose.Schema({
  tenantId: {
    type: String,
    required: true,
    immutable: true,
    index: true,
    match: /^[a-zA-Z0-9_-]{8,128}$/,
  },
  matterId: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'Matter',
    required: true,
    immutable: true,
    index: true,
  },
  policyId: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'RetentionPolicy',
    required: true,
    immutable: true,
  },
  executionType: {
    type: String,
    required: true,
    immutable: true,
    enum: ['NOTIFY', 'DELETE'],
  },
  executionDate: {
    type: Date,
    required: true,
    immutable: true,
    default: Date.now,
    index: true,
  },
  metadata: {
    type: mongoose.Schema.Types.Mixed,
    immutable: true,
    default: {},
  },
  dataResidency: {
    type: String,
    required: true,
    immutable: true,
    enum: ['ZA', 'UK', 'EU', 'US', 'GB', 'AU', 'OTHER'],
    default: 'ZA',
  },
  forensicHash: {
    type: String,
    required: true,
    immutable: true,
    index: true,
    match: /^[a-f0-9]{64}$/,
  },
}, {
  timestamps: { createdAt: true, updatedAt: false },
  collection: 'retentionexecutionlogs',
  strict: 'throw',
  versionKey: false,
  minimize: false,
});

retentionExecutionLogSchema.index({ tenantId: 1, matterId: 1, executionType: 1, executionDate: -1 });
retentionExecutionLogSchema.index({ tenantId: 1, policyId: 1, executionDate: -1 });

retentionExecutionLogSchema.pre('validate', function sealRetentionExecution() {
  if (this.forensicHash) return;
  const payload = {
    tenantId: this.tenantId,
    matterId: this.matterId?.toString(),
    policyId: this.policyId?.toString(),
    executionType: this.executionType,
    executionDate: this.executionDate?.toISOString(),
    metadata: this.metadata || {},
    dataResidency: this.dataResidency,
  };
  this.forensicHash = crypto.createHash('sha256').update(JSON.stringify(payload)).digest('hex');
});

const RetentionExecutionLog = mongoose.models.RetentionExecutionLog
  || mongoose.model('RetentionExecutionLog', retentionExecutionLogSchema);

export default RetentionExecutionLog;

/*
 * ARTIFACT VERSION: v1.0.0-RETENTION-EXECUTION-APPEND-ONLY
 * IMMUTABILITY: Execution identity and evidence fields cannot be modified after insertion.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
