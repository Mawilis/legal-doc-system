/**
 * TITLE: WILSY OS CRM Source-Owned Commercial Work Client
 * VERSION: v1.0.0-P0-ATOMIC-SALES-INTAKE-TRANSPORT
 * AUTHORITY: Python EOS CRM Lead and owner work sources.
 * EPITOME: Strict source readback and idempotent authenticated command transport.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/services/ownerCommercialWorkspaceService.js
 * COLLABORATION / OWNERSHIP: CRM work, Lead intake, Sales daily execution and My Work.
 * CERTIFICATION / UPDATE DATE: 2026-12-04
 * CHANGELOG: v1.0.0-P0-ATOMIC-SALES-INTAKE-TRANSPORT formalizes existing source client and adds strict automatic lead/follow-up intake response validation.
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No browser-persisted secrets or third-party delivery.
 * TENANT BOUNDARY: Tenant and principal are assigned by EOS, not client payload.
 * AUTHORITY BOUNDARY: Transport neither grants role nor creates work outside CRM.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */


/**
 * Create one canonical CRM lead and its first assigned seller follow-up.
 * The server alone derives tenant, owner and IDs. The caller owns a stable
 * idempotency key across retries of the exact payload; no local task is made.
 */
export async function intakeSalesLeadWithFollowUp(input, idempotencyKey) {
  if (typeof idempotencyKey !== 'string'
      || !idempotencyKey.trim() || idempotencyKey.length > 160) {
    throw new Error('SALES_INTAKE_IDEMPOTENCY_REQUIRED');
  }
  const response = await api.post(
    '/crm/owner-workspace/sales-leads/intake-with-follow-up',
    input,
    { headers: { 'Idempotency-Key': idempotencyKey } },
  );
  const data = response?.data;
  if (
    data?.schema !== 'WILSY-SALES-LEAD-ATOMIC-INTAKE/V1'
    || data.source_verified !== true
    || typeof data.lead_id !== 'string'
    || typeof data.work_item_id !== 'string'
    || typeof data.replayed !== 'boolean'
  ) {
    throw new Error('SALES_INTAKE_RECEIPT_INVALID');
  }
  return Object.freeze({ ...data });
}

import api from './api.js';

export async function readOwnerCommercialWorkspace() {
  const response = await api.get('/crm/owner-workspace');
  const value = response?.data;
  if (
    !value ||
    value.schema !== 'WILSY-OWNER-COMMERCIAL-WORKSPACE/V1' ||
    typeof value.tenant_id !== 'string' ||
    !Array.isArray(value.items)
  ) {
    throw new Error('OWNER_WORKSPACE_RESPONSE_INVALID');
  }
  return Object.freeze({
    tenantId: value.tenant_id,
    generatedAt: value.generated_at,
    items: Object.freeze(value.items.map(item => Object.freeze({ ...item }))),
  });
}

export async function createOwnerCommercialWorkItem(input) {
  const key = globalThis.crypto?.randomUUID?.()
    || `owner-work-${Date.now()}-${Math.random().toString(16).slice(2)}`;
  const response = await api.post(
    '/crm/owner-workspace/work-items',
    input,
    { headers: { 'Idempotency-Key': key } },
  );
  return response?.data;
}

export async function completeOwnerCommercialWorkItem(workItemId, completionNote) {
  const response = await api.post(
    `/crm/owner-workspace/work-items/${encodeURIComponent(workItemId)}/complete`,
    { completion_note: completionNote },
  );
  return response?.data;
}

export async function readPersonalSalesWork() {
  const response = await api.get('/crm/owner-workspace/my-sales-work');
  const data = response?.data;
  if (
    data?.schema !== 'WILSY-SALES-PERSONAL-WORK/V1'
    || typeof data.tenant_id !== 'string'
    || typeof data.principal_id !== 'string'
    || !Array.isArray(data.items)
    || data.items.some(item => (
      item.tenant_id !== data.tenant_id
      || item.owner_principal_id !== data.principal_id
      || item.source_type !== 'CRM_LEAD'
      || typeof item.source_id !== 'string'
      || typeof item.work_item_id !== 'string'
    ))
  ) {
    throw new Error('SALES_PERSONAL_WORK_SOURCE_INVALID');
  }
  return Object.freeze({
    tenantId: data.tenant_id, principalId: data.principal_id,
    items: Object.freeze(data.items.map(item => Object.freeze({ ...item }))),
  });
}

export async function readActionableSalesLeads() {
  const response = await api.get('/crm/owner-workspace/sales-leads/actionable');
  const value = response?.data;
  if (
    !value || value.schema !== 'WILSY-SALES-ACTIONABLE-LEAD-WORKLIST/V1'
    || typeof value.tenant_id !== 'string'
    || typeof value.principal_id !== 'string'
    || !Array.isArray(value.items)
    || value.items.some(item => (
      typeof item.lead_id !== 'string'
      || typeof item.company_name !== 'string'
      || !['NEW', 'PROSPECTING'].includes(item.status)
      || typeof item.due_at !== 'string'
      || typeof item.emitted !== 'boolean'
      || (item.emitted && typeof item.work_item_id !== 'string')
    ))
  ) {
    throw new Error('SALES_LEAD_WORKLIST_SOURCE_INVALID');
  }
  return Object.freeze({
    tenantId: value.tenant_id,
    principalId: value.principal_id,
    items: Object.freeze(value.items.map(item => Object.freeze({ ...item }))),
    hasMore: value.has_more === true,
  });
}

export async function emitSalesLeadFollowUp(leadId) {
  if (typeof leadId !== 'string' || !leadId.trim()) {
    throw new Error('SALES_LEAD_ID_REQUIRED');
  }
  const response = await api.post(
    `/crm/owner-workspace/sales-leads/${encodeURIComponent(leadId)}/emit-follow-up`,
  );
  const data = response?.data;
  if (
    data?.schema !== 'WILSY-SALES-LEAD-WORK-EMISSION/V1'
    || data.source_verified !== true || data.lead_id !== leadId
    || typeof data.work_item_id !== 'string'
    || data.work_type !== 'SALES_LEAD_FOLLOW_UP'
  ) {
    throw new Error('SALES_LEAD_EMISSION_RECEIPT_INVALID');
  }
  return data;
}

export async function readSalesLeadWorkEmission(leadId) {
  const response = await api.get(
    `/crm/owner-workspace/sales-leads/${encodeURIComponent(leadId)}/work-emission`,
  );
  const data = response?.data;
  if (
    data?.schema !== 'WILSY-SALES-LEAD-WORK-EMISSION/V1'
    || data?.source_verified !== true || data.lead_id !== leadId
    || typeof data.work_item_id !== 'string'
    || typeof data.work_status !== 'string'
    || (data.work_status === 'COMPLETED' && (
      data.completion_audit_verified !== true
      || typeof data.completion_audit_fingerprint !== 'string'
      || !/^[0-9a-f]{128}$/.test(data.completion_audit_fingerprint)
    ))
  ) {
    throw new Error('SALES_LEAD_SOURCE_READBACK_INVALID');
  }
  return data;
}

/*
 * ARTIFACT: client/src/services/ownerCommercialWorkspaceService.js
 * VERSION: v1.0.0-P0-ATOMIC-SALES-INTAKE-TRANSPORT
 * AUTHORITY BOUNDARY: EOS IAM and CRM source only; client cannot grant authority.
 * TENANT POSTURE: Server-authenticated exact tenant and principal.
 * FAIL-CLOSED POSTURE: Malformed source receipts deny success.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
