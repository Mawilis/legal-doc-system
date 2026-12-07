/**
 * TITLE: WILSY OS Source-Owned Tenant Module Work Client
 * VERSION: v1.4.0-P0-SOURCE-VERIFIED-MODULE-CREATION
 * AUTHORITY: EOS tenant module endpoints exclusively.
 * EPITOME: Fail-closed source owner readback and manager-assigned workforce execution.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/services/tenantModuleWorkspaceService.js
 * COLLABORATION / OWNERSHIP: TenantModuleWorkspace and module EOS router.
 * CERTIFICATION / UPDATE DATE: 2026-12-07
 * CHANGELOG: v1.4.0-P0-SOURCE-VERIFIED-MODULE-CREATION requires exact tenant, secure bounded command key and a source-owned work identity for creation; never invents a browser fallback idempotency key or accepts a foreign-tenant receipt.
 * HISTORICAL CHANGELOG: v1.3.1-P0-BOUND-WORKSPACE-READ requires exact authenticated tenant before reading a module workspace; unbound responses never become UI state.
 * HISTORICAL CHANGELOG: v1.3.0-P0-EXACT-TENANT-COMMAND-READBACK requires caller-bound tenant scope for module assignment and completion, rejects foreign or empty-tenant receipts and evidence, and never upgrades ambiguous completion to success.
 * CHANGELOG: v1.2.0-P0-CANONICAL-MODULE-OWNER-CONTRACT rejects missing or corrupt owner and assignment-revision readback, and requires nonempty receipt tenant.
 * HISTORICAL CHANGELOG: v1.1.0-P0-INDEPENDENT-COMPLETION-RECEIPT requires independently persisted completion audit before returning a successful completion receipt.
 * HISTORICAL CHANGELOG: v1.0.0-P0-MODULE-WORKER-SELECTION-AND-CAS adds authenticated module recipient picker and revision-bound command receipt validation.
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No generated employee identities or authority grants.
 * TENANT BOUNDARY: Every worker list is bound to the authenticated active tenant.
 * AUTHORITY BOUNDARY: Backend IAM and workforce relationship remain sole admission.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import api from './api.js';

const MODULES = Object.freeze({
  OPERATIONS: Object.freeze({
    productId: 'OPERATIONS',
    workspaceKey: 'OPERATIONS_DASHBOARD',
    path: 'operations',
    label: 'Operations',
  }),
  INTELLIGENCE: Object.freeze({
    productId: 'INTELLIGENCE',
    workspaceKey: 'INTELLIGENCE_DASHBOARD',
    path: 'intelligence',
    label: 'Intelligence',
  }),
});

function moduleDescriptor(moduleId) {
  const descriptor = MODULES[moduleId];
  if (!descriptor) throw new Error('TENANT_MODULE_NOT_SUPPORTED');
  return descriptor;
}

export async function readTenantModuleWorkspace(moduleId, expectedTenantId) {
  const descriptor = moduleDescriptor(moduleId);
  if (typeof expectedTenantId !== 'string' || !expectedTenantId.trim()
    || expectedTenantId !== expectedTenantId.trim()) {
    throw new Error('TENANT_MODULE_WORKSPACE_TENANT_REQUIRED');
  }
  const response = await api.get(`/tenant-modules/${descriptor.path}/workspace`, {
    timeout: 12000,
    forceNetworkRetry: true,
  });
  const value = response?.data;
  const validItems = Array.isArray(value?.items) && value.items.every(item => (
    item &&
    item.schema === 'WILSY-TENANT-MODULE-WORK-ITEM/V1' &&
    item.tenant_id === value.tenant_id &&
    typeof item.work_item_id === 'string' &&
    typeof item.title === 'string' &&
    typeof item.created_by_principal_id === 'string' &&
    item.created_by_principal_id.trim().length > 0 &&
    Object.prototype.hasOwnProperty.call(item, 'owner_principal_id') &&
    (item.owner_principal_id === null || (
      typeof item.owner_principal_id === 'string' &&
      item.owner_principal_id.trim().length > 0
    )) &&
    Number.isSafeInteger(item.assignment_revision) &&
    item.assignment_revision >= 0 &&
    (item.assignment_revision !== 0
      || item.owner_principal_id === item.created_by_principal_id) &&
    ['TASK', 'REMINDER', 'FOLLOW_UP'].includes(item.kind) &&
    ['OPEN', 'IN_PROGRESS', 'BLOCKED'].includes(item.status) &&
    ['CRITICAL', 'HIGH', 'NORMAL', 'LOW'].includes(item.priority) &&
    (item.due_at === null || typeof item.due_at === 'string') &&
    Number.isInteger(item.queue_position) &&
    typeof item.is_overdue === 'boolean' &&
    typeof item.is_due_today === 'boolean'
  ));
  if (
    !value ||
    value.schema !== 'WILSY-TENANT-MODULE-WORKSPACE/V1' ||
    value.product_id !== descriptor.productId ||
    value.workspace_key !== descriptor.workspaceKey ||
    typeof value.tenant_id !== 'string' ||
    value.tenant_id !== expectedTenantId ||
    typeof value.entitlement_id !== 'string' ||
    !Number.isInteger(value.entitlement_revision) ||
    typeof value.entitlement_fingerprint !== 'string' ||
    !/^[0-9a-f]{128}$/.test(value.entitlement_fingerprint) ||
    value.entitlement_state !== 'ACTIVE' ||
    !validItems
  ) {
    throw new Error('TENANT_MODULE_WORKSPACE_RESPONSE_INVALID');
  }
  return Object.freeze({
    tenantId: value.tenant_id,
    productId: value.product_id,
    workspaceKey: value.workspace_key,
    entitlement: Object.freeze({
      id: value.entitlement_id,
      revision: value.entitlement_revision,
      fingerprint: value.entitlement_fingerprint,
      state: value.entitlement_state,
    }),
    generatedAt: value.generated_at,
    items: Object.freeze(value.items.map(item => Object.freeze({ ...item }))),
  });
}

export async function createTenantModuleWorkItem(moduleId, input, idempotencyKey, expectedTenantId) {
  const descriptor = moduleDescriptor(moduleId);
  if (typeof expectedTenantId !== 'string' || !expectedTenantId.trim()
    || expectedTenantId !== expectedTenantId.trim()) {
    throw new Error('MODULE_CREATE_TENANT_REQUIRED');
  }
  if (typeof idempotencyKey !== 'string' || !idempotencyKey.trim()
    || idempotencyKey !== idempotencyKey.trim() || idempotencyKey.length > 160) {
    throw new Error('MODULE_CREATE_IDEMPOTENCY_REQUIRED');
  }
  const key = idempotencyKey;
  const response = await api.post(
    `/tenant-modules/${descriptor.path}/workspace/work-items`,
    input,
    { headers: { 'Idempotency-Key': key }, timeout: 12000 },
  );
  const item = response?.data;
  if (item?.tenant_id !== expectedTenantId
    || typeof item?.work_item_id !== 'string' || !/^tmw_[0-9a-f]{32}$/.test(item.work_item_id)
    || item.status !== 'OPEN' || item.created_by_principal_id == null
    || typeof item.created_by_principal_id !== 'string' || !item.created_by_principal_id.trim()) {
    throw new Error('MODULE_CREATE_RECEIPT_INVALID');
  }
  return item;
}

export async function readTenantModuleEligibleRecipients(
  moduleId, expectedTenantId, after = null,
) {
  const descriptor = moduleDescriptor(moduleId);
  if (!expectedTenantId || typeof expectedTenantId !== 'string') {
    throw new Error('MODULE_RECIPIENT_TENANT_REQUIRED');
  }
  const query = after ? `?after=${encodeURIComponent(after)}` : '';
  const { data } = await api.get(
    `/tenant-modules/${descriptor.path}/workspace/eligible-recipients${query}`,
    { timeout: 12000, forceNetworkRetry: true },
  );
  if (
    data?.schema !== 'WILSY-MODULE-ELIGIBLE-RECIPIENTS/V1'
    || data.tenant_id !== expectedTenantId
    || data.module !== descriptor.path
    || !Array.isArray(data.items)
    || data.items.some(row => !row || row.admission !== 'CURRENT'
      || typeof row.principal_id !== 'string' || !row.principal_id.trim())
    || (data.next_cursor !== null && typeof data.next_cursor !== 'string')
  ) {
    throw new Error('MODULE_RECIPIENT_SOURCE_INVALID');
  }
  return data;
}

export async function transitionTenantModuleWorkAssignment(
  moduleId, workItemId, action, command, idempotencyKey, expectedTenantId,
) {
  const descriptor = moduleDescriptor(moduleId);
  if (typeof expectedTenantId !== 'string' || !expectedTenantId.trim()
    || expectedTenantId !== expectedTenantId.trim()) {
    throw new Error('MODULE_ASSIGNMENT_TENANT_REQUIRED');
  }
  if (!['assign', 'reassign', 'revoke'].includes(action)
    || typeof idempotencyKey !== 'string' || !idempotencyKey
    || !Number.isSafeInteger(command?.expected_revision)
    || command.expected_revision < 0
    || typeof command?.reason !== 'string' || command.reason.trim().length < 3) {
    throw new Error('MODULE_ASSIGNMENT_COMMAND_INVALID');
  }
  const { data } = await api.post(
    `/tenant-modules/${descriptor.path}/workspace/work-items/${encodeURIComponent(workItemId)}/${action}`,
    command,
    { timeout: 12000, headers: { 'Idempotency-Key': idempotencyKey } },
  );
  if (data?.tenant_id !== expectedTenantId) {
    throw new Error('MODULE_ASSIGNMENT_RECEIPT_SCOPE_INVALID');
  }
  if (data?.work_item_id !== workItemId || data?.module !== descriptor.path
    || data?.revision !== command.expected_revision + 1
    || data?.assignee_principal_id !== command.recipient_principal_id
    || data?.status !== (action === 'revoke' ? 'REVOKED' : 'ACTIVE')) {
    throw new Error('MODULE_ASSIGNMENT_RECEIPT_INVALID');
  }
  return data;
}

export async function completeTenantModuleWorkItem(moduleId, workItemId, completionNote, expectedTenantId) {
  const descriptor = moduleDescriptor(moduleId);
  if (typeof expectedTenantId !== 'string' || !expectedTenantId.trim()
    || expectedTenantId !== expectedTenantId.trim()) {
    throw new Error('MODULE_COMPLETION_TENANT_REQUIRED');
  }
  const route = `/tenant-modules/${descriptor.path}/workspace/work-items/${encodeURIComponent(workItemId)}`;
  const response = await api.post(
    route + '/complete',
    { completion_note: completionNote },
    { timeout: 12000 },
  );
  const receipt = response?.data;
  if (receipt?.work_item_id !== workItemId || receipt?.status !== 'COMPLETED'
    || receipt?.tenant_id !== expectedTenantId
    || typeof receipt?.completed_at !== 'string' || !receipt.completed_at.trim()) {
    throw new Error('MODULE_COMPLETION_RECEIPT_INVALID');
  }
  const { data: evidence } = await api.get(
    route + '/completion-evidence',
    { timeout: 12000, forceNetworkRetry: true },
  );
  if (evidence?.schema !== 'WILSY-MODULE-COMPLETION-READBACK/V1'
    || evidence?.verified !== true || evidence?.module !== descriptor.path
    || evidence?.work_item_id !== workItemId
    || evidence?.tenant_id !== expectedTenantId
    || typeof evidence?.owner_principal_id !== 'string'
    || !evidence.owner_principal_id.trim()
    || evidence?.owner_principal_id !== evidence?.event?.actor_principal_id
    || evidence?.event?.owner_principal_id !== evidence?.owner_principal_id
    || evidence?.event?.work_item_id !== workItemId
    || evidence?.event?.tenant_id !== expectedTenantId
    || evidence?.event?.module !== descriptor.path
    || evidence?.event?.operation !== 'COMPLETE'
    || !Number.isSafeInteger(evidence?.assignment_revision)
    || evidence?.event?.assignment_revision !== evidence?.assignment_revision
    || !/^[a-f0-9]{128}$/.test(String(evidence?.event?.fingerprint || ''))
    || evidence?.event?.completion_note !== completionNote
    || evidence?.task?.status !== 'COMPLETED'
    || evidence?.task?.work_item_id !== workItemId
    || evidence?.task?.tenant_id !== expectedTenantId
    || evidence?.task?.completed_at !== receipt.completed_at
    || evidence?.event?.completed_at !== receipt.completed_at
    || evidence?.task?.completion_note !== completionNote
    || evidence?.task?.updated_at !== evidence?.event?.after_updated_at) {
    throw new Error('MODULE_COMPLETION_AUDIT_READBACK_UNVERIFIED');
  }
  return { ...receipt, evidence_verified: true };
}

// ARTIFACT: client/src/services/tenantModuleWorkspaceService.js
// VERSION: v1.4.0-P0-SOURCE-VERIFIED-MODULE-CREATION
// AUTHORITY BOUNDARY: Client validates EOS receipts; no client-issued authority.
// TENANT POSTURE: Exact tenant recipient catalogue and source owner.
// FAIL-CLOSED POSTURE: Malformed assignment receipts rejected.
// FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
// END OF WILSY OS SOVEREIGN ARTIFACT
