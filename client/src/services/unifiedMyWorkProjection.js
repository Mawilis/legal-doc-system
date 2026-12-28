/**
 * TITLE: WILSY OS Unified My Work Client Projection Contract
 * VERSION: v1.18.0-OPTIONAL-SOURCE-OVERDUE-VALIDATION
 * CHANGELOG: v1.18.0-OPTIONAL-SOURCE-OVERDUE-VALIDATION Rejects misbound enrollment tasks and generic completion paths.
 * CHANGELOG: v1.18.0-OPTIONAL-SOURCE-OVERDUE-VALIDATION accepts the additive EOS source_overdue_counts summary when present, validates exact admitted-source coverage and row parity, and remains compatible with older EOS payloads that omit the optional field.
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Validates the existing EOS My Work read shape consistently across
 *          Daily Attention, Headquarters, and My Work without creating authority.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/services/unifiedMyWorkProjection.js
 * COLLABORATION / OWNERSHIP: Python EOS owns visibility, records and commands;
 *                            authenticated client views consume this validator.
 * CERTIFICATION / UPDATE DATE: 2026-12-15
 * HISTORICAL CHANGELOG: v1.16.0-AUDITED-WORKSPACE-DESIGNATION-VALIDATION validates exact department workspace provenance independently of source work purpose; absent legacy provenance grants no Engineering designation.
 * HISTORICAL CHANGELOG: v1.15.0-PROJECT-DEPARTMENT-VALIDATION rejects malformed or non-Projects department metadata; absent evidence remains unknown.
 * HISTORICAL CHANGELOG: v1.14.0-CUSTOMER-SUCCESS-SOURCE-VALIDATION validates exact-owner Customer Success task identity, revision, nonterminal state and governed source destination without granting case authority.
 * HISTORICAL CHANGELOG: v1.13.0-HR23-SOURCE-KEY-CONTRACT-REPAIR restored Founder funding and Legal template source identity validation.
 * HISTORICAL CHANGELOG: v1.12.0-P0-TENANT-AGREEMENT-WORK-ROUTE validates owned tenant HR agreement work identity and resolves canonical People offer navigation from a source-backed task.
 * HISTORICAL CHANGELOG: v1.11.1-DUPLICATE-TAIL-SYNTAX-REPAIR preserves the exact previous client projection validator and repairs malformed legacy syntax.\n * HISTORICAL CHANGELOG: v1.10.0-HR23-FUNDING-RESERVE-RELEASE-VALIDATOR rejects malformed, foreign-principal or unversioned Finance reserve/release tasks before rendering an EOS command.\n * HISTORICAL CHANGELOG: v1.9.0-HR23-FINANCE-DOSSIER-WORK-VALIDATOR rejects foreign or unversioned HR23 Finance agreement reviews before an action can be rendered.\n * HISTORICAL CHANGELOG: v1.8.0-HR23-FOUNDER-AGREEMENT-VALIDATOR rejects foreign, unversioned or malformed Founder FEI work before rendering actionable My Work and preserves exact revision for deep linking.\n * HISTORICAL CHANGELOG: v1.7.0-HR18-FINANCE-REVISION-VALIDATOR enforces Finance task revision, exact owner principal and source identity before any decision action.
 * HISTORICAL CHANGELOG: v1.6.0-HR03-APPROVAL-DESTINATION introduces one pure, fail-closed destination resolver for EOS-admitted work identities: CRM and other admitted sources retain their My Work task shell, while Projects uses its authorized Projects task locator; no source service or IAM authority is transferred.
 * CHANGELOG: v1.4.1-READINESS-VERSION-SKEW-FAIL-SAFE accepts
 *            a wholly absent optional readiness extension from older EOS
 *            without asserting READY; partially present or inconsistent
 *            evidence remains invalid. Tenant and action checks are unchanged.
 * CHANGELOG: v1.4.0-VERIFIED-PROJECT-DEPENDENCY-CONTRACT validates
 *            exact Projects readiness and predecessor counts without
 *            granting visibility or source command authority.
 * CHANGELOG: v1.3.1-EXACT-AUDIENCE-VERSION-CERT preserves the
 *            historical HR source-admission changelog and refines the
 *            strict purpose envelope contract without permitting inference.
 * CHANGELOG: v1.3.0-SOURCE-WORK-AUDIENCE-CONTRACT validates
 *            additive exact-source Operating / Platform Build / Unclassified
 *            purpose claims with provenance, while preserving legacy unknown
 *            classification as unclassified. No title or role-based inference.
 * CHANGELOG: v1.2.0-PROJECTS-SOURCE-CLIENT-ACCEPTANCE recognizes
 *            separately admitted PROJECTS queue rows, verifying project
 *            ID, own-assignee scope and date-only deadline metadata without
 *            inventing priority, overdue instant or source command authority.
 * CHANGELOG: v1.2.0-PROJECTS-SOURCE-CLIENT-ACCEPTANCE recognizes the EOS-owned HR
 *            source identifier without creating a browser HR permission or
 *            command path. v1.0.0-SOURCE-COVERAGE-CONTRACT establishes one pure validation
 *            contract for tenant/principal scope, source admission, source
 *            counts, row identity, summary counts and command-authority claims.
 * COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
 * SECURITY / PRIVACY POSTURE: Pure in-memory validation; no persistence, logs,
 *                             network requests, or browser storage.
 * TENANT BOUNDARY: Requires exact requested tenant and principal when supplied.
 * AUTHORITY BOUNDARY: Source metadata is projection scope only; source services
 *                     remain exclusive command owners.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively executes funds.
 */
const SCHEMA = 'WILSY-OS-UNIFIED-MY-WORK/V1';
const SOURCES = Object.freeze({
  LEGAL: 'Legal',
  OPERATIONS: 'Operations',
  INTELLIGENCE: 'Intelligence',
  CRM: 'CRM',
  CUSTOMER_SUCCESS: 'Customer Success',
  HR: 'HR & Hiring',
  PROJECTS: 'Projects & Delivery',
});
const VALID_PRIORITIES = new Set(['CRITICAL', 'HIGH', 'NORMAL', 'LOW']);

const validCount = (value) => Number.isSafeInteger(value) && value >= 0;

/**
 * Validate the established EOS aggregate without adding client authority.
 *
 * @description Checks schema, exact optional caller scope, row identity,
 *   summary counts, source admission/count parity, and source-owned command
 *   declarations before any consumer renders a projection.
 * @collaboration Daily Attention, Headquarters Daily Brief, and My Work.
 * @institutional A shared fail-closed contract prevents consumers from
 *   disagreeing about which authorized sources contributed to one snapshot.
 * @param {Object} payload EOS WILSY-OS-UNIFIED-MY-WORK/V1 response body.
 * @param {{tenantId?: string, principalId?: string}} [expectedScope]
 *   Authenticated client scope used only to reject a mismatched response.
 * @returns {Object} The same validated payload; no copy or new authority.
 * @throws {Error} Stable projection contract codes for invalid data or scope.
 */
export function assertUnifiedMyWorkProjection(payload, expectedScope = {}) {
  if (
    !payload || typeof payload !== 'object' || Array.isArray(payload)
    || payload.schema !== SCHEMA
    || typeof payload.tenant_id !== 'string' || !payload.tenant_id
    || typeof payload.principal_id !== 'string' || !payload.principal_id
    || typeof payload.as_of !== 'string'
    || Number.isNaN(new Date(payload.as_of).getTime())
    || !Array.isArray(payload.items)
    || !payload.summary || typeof payload.summary !== 'object'
    || Array.isArray(payload.summary)
    || !validCount(payload.summary.active_count)
    || !validCount(payload.summary.overdue_count)
    || payload.summary.active_count !== payload.items.length
    || payload.authority?.commands_owned_by !== 'SOURCE_SERVICES'
    || payload.authority?.permits_completion !== false
  ) {
    throw new Error('ATTENTION_PROJECTION_INVALID');
  }

  if (
    (expectedScope.tenantId && payload.tenant_id !== expectedScope.tenantId)
    || (expectedScope.principalId && payload.principal_id !== expectedScope.principalId)
  ) {
    throw new Error('MY_WORK_SCOPE_MISMATCH');
  }

  const included = payload.sources_included;
  const sourceCounts = payload.summary.source_counts;
  const sourceOverdueCounts = payload.summary.source_overdue_counts;
  if (
    !Array.isArray(included)
    || !sourceCounts || typeof sourceCounts !== 'object'
    || Array.isArray(sourceCounts)
    || (sourceOverdueCounts !== undefined && (!sourceOverdueCounts || typeof sourceOverdueCounts !== 'object' || Array.isArray(sourceOverdueCounts)))
  ) {
    throw new Error('ATTENTION_SOURCE_COVERAGE_INVALID');
  }

  const includedSet = new Set();
  for (const source of included) {
    if (
      typeof source !== 'string'
      || !Object.hasOwn(SOURCES, source)
      || includedSet.has(source)
    ) {
      throw new Error('ATTENTION_SOURCE_COVERAGE_INVALID');
    }
    includedSet.add(source);
  }

  const countSources = Object.keys(sourceCounts);
  if (
    countSources.length !== includedSet.size
    || countSources.some((source) => !includedSet.has(source))
  ) {
    throw new Error('ATTENTION_SOURCE_COVERAGE_INVALID');
  }

  const seen = new Set();
  const observedCounts = new Map();
  let observedOverdue = 0;
  const observedOverdueCounts = new Map();
  for (const item of payload.items) {
    if (
      !item || typeof item !== 'object' || Array.isArray(item)
      || !Object.hasOwn(SOURCES, item.source)
      || !includedSet.has(item.source)
      || typeof item.work_item_id !== 'string' || !item.work_item_id.trim()
      || item.source_key !== item.source + ':' + item.work_item_id
      || seen.has(item.source_key)
      || typeof item.title !== 'string' || !item.title.trim()
      || !VALID_PRIORITIES.has(item.priority)
      || typeof item.is_overdue !== 'boolean'
      || (item.due_at !== null && item.due_at !== undefined
        && (typeof item.due_at !== 'string'
          || Number.isNaN(new Date(item.due_at).getTime())))
      || (Object.hasOwn(item, 'tenant_id') && item.tenant_id !== payload.tenant_id)
      || (Object.hasOwn(item, 'audience') && (
        !['OPERATING', 'PLATFORM_BUILD', 'UNCLASSIFIED'].includes(item.audience)
        || typeof item.critical_gate !== 'boolean'
        || (item.audience === 'UNCLASSIFIED'
          ? (item.critical_gate !== false || item.audience_evidence_ref != null
            || item.audience_source_revision != null)
          : (typeof item.audience_evidence_ref !== 'string'
            || !item.audience_evidence_ref.trim()
            || !Number.isSafeInteger(item.audience_source_revision)
            || item.audience_source_revision < 1
            || (item.critical_gate && item.audience !== 'PLATFORM_BUILD')))
      ))
      || (item.source === 'HR' && (
        item.kind === 'HR_FINANCE_BUDGET_DECISION'
        || item.kind === 'HR_FINANCE_OFFER_REVIEW'
      ) && (
        !Number.isSafeInteger(item.revision) || item.revision < 1
        || item.owner_principal_id !== payload.principal_id
        || !item.work_item_id.startsWith(
          item.kind === 'HR_FINANCE_BUDGET_DECISION'
            ? 'FINANCE:BUDGET:' : 'FINANCE:OFFER:'
        )
      ))
      || (item.source === 'HR' && item.kind === 'HR_CANDIDATE_ENROLLMENT' && (
        !/^CANDIDATE_ENROLLMENT:(PROPOSAL|REVIEW|PROVISION):[A-Za-z0-9][A-Za-z0-9._:-]{0,179}$/.test(item.work_item_id)
        || !Number.isSafeInteger(item.revision) || item.revision < 1
        || item.owner_principal_id !== payload.principal_id || item.completion_route != null
        || item.action_authority !== 'SOURCE_SERVICE_ONLY'
      ))
      || (item.source === 'HR' && item.kind === 'HR_TENANT_AGREEMENT_PREPARE' && (
        !/^AGREEMENT_PREPARE:[A-Za-z0-9][A-Za-z0-9._:-]{3,179}$/.test(item.work_item_id)
        || !Number.isSafeInteger(item.revision) || item.revision < 1
        || item.owner_principal_id !== payload.principal_id
        || item.status !== 'PENDING_ACTION'
        || item.completion_route != null
        || item.action_authority !== 'SOURCE_SERVICE_ONLY'
      ))
      || (item.source === 'HR' && item.kind === 'HR_FOUNDER_AGREEMENT_EXECUTION' && (
        !/^FOUNDER_AGREEMENT:FEI-[A-F0-9]{32}:EXECUTE$/.test(item.work_item_id)
        || !Number.isSafeInteger(item.revision) || item.revision < 1
        || item.owner_principal_id !== payload.principal_id
        || item.status !== 'PENDING_ACTION'
        || item.completion_route != null
      ))
      || (item.source === 'HR' && item.kind === 'HR_FOUNDER_AGREEMENT_FINANCE_REVIEW' && (
        !/^FOUNDER_AGREEMENT_FINANCE:FAG-[A-F0-9]{32}:REVIEW$/.test(item.work_item_id)
        || !Number.isSafeInteger(item.revision) || item.revision < 1
        || item.owner_principal_id !== payload.principal_id
        || item.status !== 'PENDING_ACTION'
        || item.completion_route != null
      ))
      || (item.source === 'HR' && [
        'HR_FOUNDER_AGREEMENT_FUNDING_RESERVE',
        'HR_FOUNDER_AGREEMENT_FUNDING_RELEASE',
      ].includes(item.kind) && (
        !/^FOUNDER_AGREEMENT_FUNDING:FAG-[A-F0-9]{32}:(RESERVE|RELEASE)$/.test(item.work_item_id)
        || !item.work_item_id.endsWith(
          item.kind === 'HR_FOUNDER_AGREEMENT_FUNDING_RESERVE' ? ':RESERVE' : ':RELEASE')
        || !Number.isSafeInteger(item.revision) || item.revision < 1
        || item.owner_principal_id !== payload.principal_id
        || item.status !== 'PENDING_ACTION'
        || item.completion_route != null
      ))
      || (item.source === 'HR' && item.kind === 'HR_EMPLOYMENT_LEGAL_TEMPLATE_REVIEW' && (
        !/^LEGAL_TEMPLATE:ELT-[A-F0-9]{32}:REVIEW$/.test(item.work_item_id)
        || !Number.isSafeInteger(item.revision) || item.revision < 1
        || item.owner_principal_id !== payload.principal_id
        || item.status !== 'PENDING_ACTION'
        || item.completion_route != null
      ))
      || (item.source === 'CUSTOMER_SUCCESS' && (
        !/^csc-[0-9a-f]{48}$/.test(item.work_item_id)
        || item.owner_principal_id !== payload.principal_id
        || item.kind !== 'CUSTOMER_SUCCESS_CASE'
        || !Number.isSafeInteger(item.revision) || item.revision < 1
        || !['OPEN', 'IN_PROGRESS', 'WAITING_CUSTOMER'].includes(item.status)
        || item.action_authority !== 'SOURCE_SERVICE_ONLY'
        || item.completion_route != null
      ))
      || (item.project_department != null && (
        item.source !== 'PROJECTS'
        || typeof item.project_department !== 'object'
        || Array.isArray(item.project_department)
        || Object.keys(item.project_department).length !== 4
        || !/^dept-[0-9a-f]{32}$/.test(item.project_department.department_id || '')
        || typeof item.project_department.name !== 'string'
        || item.project_department.name.length < 2
        || item.project_department.name.length > 100
        || item.project_department.name !== item.project_department.name.trim()
        || !Number.isSafeInteger(item.project_department.revision)
        || item.project_department.revision < 1
        || item.project_department.status !== 'ACTIVE'
      ))
      || (item.project_department_evidence != null && (
        item.source !== 'PROJECTS' || item.project_department == null
        || typeof item.project_department_evidence !== 'object' || Array.isArray(item.project_department_evidence)
        || Object.keys(item.project_department_evidence).length !== 7
        || item.project_department_evidence.tenant_id !== payload.tenant_id
        || item.project_department_evidence.project_id !== item.project_id
        || !Number.isSafeInteger(item.project_department_evidence.project_revision)
        || item.project_department_evidence.project_revision < 1
        || item.project_department_evidence.department_id !== item.project_department.department_id
        || item.project_department_evidence.department_revision !== item.project_department.revision
        || !['ENGINEERING', 'UNCLASSIFIED'].includes(item.project_department_evidence.workspace)
        || (item.project_department_evidence.workspace === 'ENGINEERING'
          ? !/^[0-9a-f]{128}$/.test(item.project_department_evidence.evidence_ref || '')
          : item.project_department_evidence.evidence_ref !== null)
      ))
      || (item.source === 'PROJECTS' && (
        typeof item.project_id !== 'string'
        || !/^prj-[0-9a-f]{48}$/.test(item.project_id)
        || !/^ptk-[0-9a-f]{48}$/.test(item.work_item_id)
        || item.owner_principal_id !== payload.principal_id
        || !['OPEN', 'IN_PROGRESS', 'BLOCKED'].includes(item.status)
        || item.due_at != null
        || (item.due_date != null && (
          typeof item.due_date !== 'string'
          || !/^\d{4}-\d{2}-\d{2}$/.test(item.due_date)
        ))
        || (['dependency_total', 'dependency_remaining', 'dependency_readiness']
          .some((field) => Object.hasOwn(item, field)) && (
            !Number.isSafeInteger(item.dependency_total)
            || item.dependency_total < 0 || item.dependency_total > 25
            || !Number.isSafeInteger(item.dependency_remaining)
            || item.dependency_remaining < 0
            || item.dependency_remaining > item.dependency_total
            || item.dependency_readiness !== (
              item.dependency_remaining > 0 ? 'WAITING' : 'READY'
            )
          ))
        || item.action_authority !== 'SOURCE_SERVICE_ONLY'
        || item.completion_route != null
      ))
    ) {
      throw new Error('ATTENTION_ITEM_INVALID');
    }
    seen.add(item.source_key);
    if (item.is_overdue) observedOverdue += 1;
    if (item.is_overdue) observedOverdueCounts.set(item.source, (observedOverdueCounts.get(item.source) || 0) + 1);
    observedCounts.set(item.source, (observedCounts.get(item.source) || 0) + 1);
  }

  if (payload.summary.overdue_count !== observedOverdue) {
    throw new Error('ATTENTION_SUMMARY_INVALID');
  }

  let total = 0;
  for (const source of included) {
    const count = sourceCounts[source];
    if (
      !validCount(count)
      || count !== (observedCounts.get(source) || 0)
    ) {
      throw new Error('ATTENTION_SOURCE_COVERAGE_INVALID');
    }
    total += count;
  }
  if (total !== payload.summary.active_count) {
    throw new Error('ATTENTION_SOURCE_COVERAGE_INVALID');
  }
  if (sourceOverdueCounts !== undefined) {
    const overdueSources = Object.keys(sourceOverdueCounts);
    if (
      overdueSources.length !== includedSet.size
      || overdueSources.some((source) => !includedSet.has(source))
      || included.some((source) => !validCount(sourceOverdueCounts[source])
        || sourceOverdueCounts[source] !== (observedOverdueCounts.get(source) || 0))
    ) {
      throw new Error('ATTENTION_SOURCE_COVERAGE_INVALID');
    }
  }

  return payload;
}

/**
 * Resolve the presentation label for a source admitted by EOS.
 *
 * @description Returns a stable UI label only for a known projection source.
 * @collaboration Daily Attention and Headquarters source filters and cards.
 * @institutional Labels describe existing source identity and do not confer
 *   source access or command permission.
 * @param {string} source EOS source identifier.
 * @returns {string|null} Known source label or null for an unknown identifier.
 */
/**
 * One navigation contract for an already admitted EOS work projection.
 * A locator is navigation-only, never a grant of Projects/CRM authority.
 * Source services independently reauthorize the destination.
 */
export function resolveUnifiedWorkDestination(item) {
  if (!item || typeof item !== 'object'
    || typeof item.source !== 'string' || !Object.hasOwn(SOURCES, item.source)
    || typeof item.work_item_id !== 'string' || !item.work_item_id.trim()
    || item.source_key !== item.source + ':' + item.work_item_id) {
    throw new Error('MY_WORK_NAVIGATION_SOURCE_INVALID');
  }
  if (item.source === 'HR' && item.kind === 'HR_TENANT_AGREEMENT_PREPARE') {
    if (!/^AGREEMENT_PREPARE:[A-Za-z0-9][A-Za-z0-9._:-]{3,179}$/.test(item.work_item_id)
      || !Number.isSafeInteger(item.revision) || item.revision < 1) {
      throw new Error('MY_WORK_AGREEMENT_DESTINATION_INVALID');
    }
    return {kind:'HR_TENANT_AGREEMENT_PREPARE',
      locator:{offer_id:item.work_item_id.slice('AGREEMENT_PREPARE:'.length)}};
  }
  if (item.source === 'HR' && item.kind === 'APPROVAL') {
    if (typeof item.approval_request_id !== 'string'
      || !/^apw_[a-f0-9]{40}$/.test(item.approval_request_id)
      || item.work_item_id !== 'approval:' + item.approval_request_id) {
      throw new Error('MY_WORK_APPROVAL_DESTINATION_INVALID');
    }
    return {kind:'HR_ORGANIZATION_APPROVAL',
      locator:{approval_id:item.approval_request_id,
        workspace:'FOUNDER_ORGANIZATION_APPROVALS'}};
  }
  if (item.source === 'CUSTOMER_SUCCESS') {
    if (item.kind !== 'CUSTOMER_SUCCESS_CASE'
      || !/^csc-[0-9a-f]{48}$/.test(item.work_item_id)
      || !Number.isSafeInteger(item.revision) || item.revision < 1) {
      throw new Error('MY_WORK_CUSTOMER_CASE_DESTINATION_INVALID');
    }
    return { kind: 'CUSTOMER_SUCCESS_CASE', locator: {
      workspace: 'CUSTOMER_SUCCESS', case_id: item.work_item_id,
      source_revision: item.revision,
    } };
  }
  if (item.source === 'PROJECTS') {
    if (typeof item.project_id !== 'string'
      || !/^prj-[a-f0-9]{48}$/.test(item.project_id)
      || !/^ptk-[a-f0-9]{48}$/.test(item.work_item_id)) {
      throw new Error('MY_WORK_PROJECT_DESTINATION_INVALID');
    }
    return { kind: 'PROJECTS_TASK', locator: {
      workspace: 'PROJECTS', project_id: item.project_id,
      task_id: item.work_item_id, participant_view: true,
    } };
  }
  return { kind: 'MY_WORK_TASK',
    href: '/headquarters?section=my-work&work=' + encodeURIComponent(item.source_key) };
}

/**
 * Canonical cross-workspace navigation for Daily Attention and Calendar.
 * The destination performs fresh authorization; this builds no grant.
 */
export function resolveUnifiedWorkRoute(item) {
  // Paginated Attention source keys can omit the source-owned project locator.
  // Only the current authenticated EOS My Work read may resolve that identity.
  if (item?.source === 'PROJECTS' && !item.project_id
    && /^ptk-[0-9a-f]{48}$/.test(item.work_item_id || '')
    && item.source_key === 'PROJECTS:' + item.work_item_id) {
    return { pathname: '/my-work', search: '',
      state: { focusWorkItem: item.source_key } };
  }
  const destination = resolveUnifiedWorkDestination(item);
  if (destination.kind === 'HR_TENANT_AGREEMENT_PREPARE') {
    return {pathname:'/people/offers',
      search:'?agreement_offer='+encodeURIComponent(destination.locator.offer_id),
      state:null};
  }
  if (destination.kind === 'CUSTOMER_SUCCESS_CASE') {
    return { pathname: '/headquarters',
      search: '?section=customer-success&case=' + encodeURIComponent(destination.locator.case_id),
      state: null };
  }
  if (destination.kind === 'PROJECTS_TASK') {
    const query = new URLSearchParams({
      section: 'projects', project: destination.locator.project_id,
      task: destination.locator.task_id,
    });
    return { pathname: '/headquarters', search: '?' + query.toString(), state: null };
  }
  return { pathname: '/my-work', search: '', state: { focusWorkItem: item.source_key } };
}

export function unifiedMyWorkSourceLabel(source) {
  return Object.hasOwn(SOURCES, source) ? SOURCES[source] : null;
}

/*
 * ARTIFACT: unifiedMyWorkProjection.js
 * VERSION: v1.18.0-OPTIONAL-SOURCE-OVERDUE-VALIDATION
 * AUTHORITY BOUNDARY: Client projection validation and source labels only.
 * TENANT POSTURE: Exact supplied scope is checked; server authorization remains canonical.
 * FAIL-CLOSED POSTURE: Malformed scope, counts, rows or source metadata are rejected.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
