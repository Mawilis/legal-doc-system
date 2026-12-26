"""
CHANGELOG: v1.78.0-OWNER-AGGREGATE-READ-GRANT adds an independent aggregate-only Owner operation; all existing directory, applicant, payroll, decision and admission authority remain unchanged.
CHANGELOG: v1.78.0-HR-PROTECTED-SCREENING-NAME-GRANTS gives separately permissioned HR Manager/Director capacities exact protected candidate-name read possession without changing normal candidate summary visibility or creating assignments.
HISTORICAL CHANGELOG: v1.78.0-OWNER-AGGREGATE-READ-GRANT adds separately assignable Customer Success agent/supervisor roles and limited Owner/Admin static case permission vocabulary; current IAM and source owner remain mandatory.
HISTORICAL CHANGELOG: v1.76.0-P0-MODULE-DELEGATION-INDEPENDENT-ROLE-GRANTS added CRM work reassignment static possession to Owner/Admin without assigning principals.
HISTORICAL CHANGELOG: v1.65.0-HR19-SELECTION-CHECKER-POSSESSION grants only separately assigned HR_DIRECTOR static selection permission, not HR Manager, interviewer or Owner; no IAM assignment is created.\nHISTORICAL CHANGELOG: v1.64.0-HR18-INDEPENDENT-FINANCE-ROLE adds separate employer budget maker and independently assignable Finance review/authorization role, without any assignment or payment grant.
HISTORICAL CHANGELOG: v1.63.0-CORPORATE-EVIDENCE-REVIEWER-ROLE adds separately assignable corporate verification-review possession to a non-Founder reviewer; no principal, employee or permission assignment is created.
CHANGELOG: v1.62.0-FOUNDER-CORPORATE-EVIDENCE-POSSESSION adds separately assignable corporate-evidence read/upload vocabulary for canonical WILSY Owner only; immutable Founder designation and actual assignment remain mandatory.
CHANGELOG: v1.61.0-CANONICAL-FOUNDER-HEADCOUNT-ROLE-POSSESSION adds headcount read/decide static possession to the existing Owner role, limited to the canonical platform-employer IAM pair and independently verified active Founder designation; no new role assignment or customer tenant grant.
CHANGELOG: v1.60.1-ORGANIZATION-READ-ROLE-ELIGIBILITY adds exact separate organization proposal read eligibility to HR Manager and HR Director, with independent active assignment still required.
CHANGELOG: v1.60.1-ORGANIZATION-READ-ROLE-ELIGIBILITY adds separately assignable HR Manager organization maker and HR Director organization maker/checker static eligibility, including canonical platform employer equivalents. Active role possession, explicit IAM assignments, independent checker and tenant fences remain mandatory.
CHANGELOG: v1.60.1-ORGANIZATION-READ-ROLE-ELIGIBILITY establishes two separately assignable,
non-inherited participant IAM roles; project record participation and live
member/entitlement/project scope remain independent mandatory conjuncts.
CHANGELOG: v1.60.1-ORGANIZATION-READ-ROLE-ELIGIBILITY defines a separately assignable
Projects tenant-owner authorization role for paying tenants across business
models. The existing WILSY-only platform role stays fenced; neither founder,
admin, employee nor manager inherits the new role or permission.
CHANGELOG: v1.57.0-CRM-OWNER-WORK-EDIT-ROLE adds a narrow own-tenant
CRM source-work editing permission to TENANT_OWNER and ENTERPRISE_ADMIN;
AUDITOR remains read-only. Static grants require independent current
membership, eligible capacity and active role assignment.
CHANGELOG: v1.56.0-PROJECTS-PLATFORM-OWNER-ROLE — Consolidated sovereign documentation without executable changes.
CHANGELOG: v1.82.0-POS-PROCUREMENT-ROLE adds a separate POS procurement maker/receiver role with no purchase-order approval or payment authority.
TITLE: WILSY OS Role Definition Policy.
CHANGELOG: v1.82.0-POS-PROCUREMENT-ROLE adds a separate POS procurement maker/receiver role with no purchase-order approval or payment authority.\nCHANGELOG: v1.81.0-HR-PRACTICE-RECOVERY-ROLE adds the separate practice recovery decision permission to HR Director only; no role assignment or production route authority.
CHANGELOG: v1.80.0-HR21-CALENDAR-ROLE-GRANTS adds dedicated own-principal Google calendar read/manage permission and least-privilege HR role eligibility.
VERSION: v1.82.0-POS-PROCUREMENT-ROLE
CHANGELOG: v1.80.0-HR21-CALENDAR-ROLE-GRANTS Adds HR Manager/Director capacity maker/checker grants and a zero-permission EMPLOYEE role marker; no principal assignments are created.
AUTHORITY: Canonical Python role identifiers and explicit permission grants.
EPITOME: Defines current tenant-scoped authorization roles, including
least-privilege subscription/plan-catalogue grants, read-only WILSY AI
usage-capacity and billing-intelligence evidence access, and dedicated inbound
merchant-configuration/provider-policy administration plus least-privilege
field-service outcome/return commands, sheriff-only process-service directory
provisioning, sheriff-only office-receipt authority, and least-privilege
law-firm client-matter visibility provisioning plus one least-privilege
LEGAL_CLIENT projection-read grant and exact Partner/Attorney Engagement
firm-decision grant, granular WILSY platform-employer HR permissions, and a
dedicated, separately assignable employee-admission authorization role without
creating tenant-wide matter reads, deputy possession, service, or financial
authority.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/auth/roles.py
COLLABORATION / OWNERSHIP: Wilson Khanyezi / Wilsy Core Engineering.
CERTIFICATION / UPDATE DATE: 2026-12-11
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2; ISO 27001.
SECURITY / PRIVACY POSTURE: Contains no credentials, principal records,
memberships or runtime secrets. A role definition never proves possession.
TENANT BOUNDARY: Current principal/tenant possession requires governed
RoleAssignmentAuthority after ACTIVE tenant membership admission; WILSY AI
usage-capacity and billing-intelligence evidence are read-only and remain
own-tenant scoped.
AUTHORITY BOUNDARY: Owns only deterministic role-to-permission policy.
Authentication, membership, role assignment, WILSY AI capacity derivation and
final authorization remain separate authorities.
FINANCIAL AUTHORITY BOUNDARY: Subscription and plan catalogue management and
WILSY AI usage-capacity and billing-intelligence evidence reads are non-financial policy capabilities;
they cannot authorize, release, execute, collect, or settle payment. Kennel EOS
remains exclusive.
CHANGELOG:
    2026-11-16 v1.56.0-PROJECTS-PLATFORM-OWNER-ROLE defines one dedicated, separately assignable Projects role with exact read/create/update/archive permissions. No existing role or principal assignment is expanded.
    2026-11-15 v1.55.0-ENTERPRISE-ADMIN-COMPANY-DOCUMENT-READ grants the
    exact existing company-document read permission to ENTERPRISE_ADMIN only.
    The central authorization composer still requires an ACTIVE same-tenant
    assignment, principal, membership and eligible business capacity, and
    hard-fences this permission to the canonical WILSY company tenant. No
    assignment, reader grant, authoring, submission, review, publication,
    delegation, ownership, entitlement, financial or wildcard authority is
    created.
    2026-11-13 v1.54.0-COMPANY-DOCUMENT-SEPARATE-ROLES adds independent exact-company document metadata only; all existing employment and other grants, eligibility and operation bindings remain unchanged. No principal assignment is created.
    2026-11-12 v1.53.0-PLATFORM-EMPLOYEE-ADMISSION-OFFICER defines one
    dedicated authorization role with only
    platform_employer:employee_admission:create. It creates no principal role
    assignment, business capacity, operation binding, admission route, employee,
    acceptance, IAM provisioning, entitlement, payroll or financial authority.
    The role remains unusable until separately assigned, eligible business-role
    and operation gates exist.
    2026-11-12 v1.52.0-PLATFORM-EMPLOYER-ROLE-GRANTS adds static potential
    grants for exact WILSY platform-employer operations to existing HR Manager,
    HR Director and tenant-owner authorization roles. Static definitions create
    no principal, membership, business-role, capacity or permission assignment;
    exact WILSY tenant scope remains enforced by tenant_authorization. No offer
    acceptance or employee-admission grant is defined.
    2026-10-21 v1.49.0-R59-P9-REASSIGNMENT-IAM-INTEGRATION
    Partner-only static issuer permission; current role assignment and matter clearance remain separate.
    2026-10-21 v1.47.0-P47-R94-WORK-ASSIGNMENT-GRANTS
    Grants legal_operations:work_assignment:write exactly once to
    LEGAL_PARTNER and LEGAL_ATTORNEY. The static grant proves no current
    possession, tenant membership, assignment scope, work-item mutation,
    completion, persistence, HTTP, or financial authority.
    2026-10-21 v1.46.0-P47-R87-ISSUER-PARTNER-GRANT
    Integrates verified P9-R103 Partner-only issuer IAM semantics.
    2026-10-20 v1.45.0-P47-R9-PARTNER-BINDING-PROVISION-GRANT
    Adds only own-tenant Partner-only practitioner matter-binding
    provisioning IAM. Active current-truth checks remain mandatory;
    no content, ethical-wall, read or financial authority is granted.
    2026-10-17 v1.44.0-P14-R20R12-WORK-COMPLETION-STATIC-GRANTS grants the exact
    legal_operations:work_item:complete permission exactly to LEGAL_PARTNER,
    LEGAL_ATTORNEY, LEGAL_PARALEGAL and LEGAL_SECRETARY. Static possession
    does not establish tenant membership, current role assignment, business-role
    eligibility, work assignment, completion authority, workflow authority or
    financial execution authority.
    2026-10-16 v1.43.0-PW-P11A-PRODUCTIVE-WORK-READ-GRANTS grants
    legal_operations:productive_work:read exactly to LEGAL_PARTNER,
    LEGAL_ATTORNEY, LEGAL_PARALEGAL and LEGAL_SECRETARY. Static policy proves
    neither current assignment nor tenant membership and creates no broader
    record, workflow, supervisory, financial, execution or settlement power.
    2026-10-13 v1.41.0-CX26-R3 grants
    legal_operations:operating_model:manage only to ENTERPRISE_ADMIN. Static
    grant remains non-possessory and does not prove ACTIVE membership,
    tenant_admin business eligibility, assignment, command admission,
    workflow, entitlement, cross-tenant, legal-act, or financial authority.
    2026-10-11 v1.39.0 grants dedicated acceptance-instrument provisioning
    exactly to LEGAL_PARTNER and LEGAL_ATTORNEY; approval remains separate.
    2026-10-11 v1.38.0-D3B-AUTH3-MATTER-DEADLINE-ROLE-GRANTS grants exact
    matter-deadline read/write permissions to LEGAL_PARTNER, LEGAL_ATTORNEY,
    and LEGAL_PARALEGAL, and read only to LEGAL_SECRETARY. Finance, Sheriff,
    Deputy, Legal Client, and every unrelated role remain deny-by-absence.
    Static grants create no assignment, membership, cross-tenant, financial,
    AI, HTTP, or Kennel execution authority.
    2026-10-09 v1.37.0-D22B3-P17-TENANT-PRODUCT-ENTITLEMENT-ISSUANCE-GRANT
    grants tenant_product_entitlement:issue exactly once to ENTERPRISE_ADMIN.
    AUDITOR and every other authorization role remain without the grant.
    2026-10-06 v1.36.0-CRM-P9C2-LEAD-ROLE-GRANTS grants
    crm:lead:create exactly to ENTERPRISE_ADMIN and crm:lead:read exactly
    to ENTERPRISE_ADMIN and AUDITOR. Static grants remain non-possessory:
    they do not prove ACTIVE tenant membership, ACTIVE assignment,
    business-role eligibility, subscription entitlement, quota, AI,
    transport, persistence mutation or financial execution authority.
    2026-10-04 v1.34.0-P0-C12E4B3B-HR-EMPLOYEE-RELATION-WRITE-GRANTS
    adds HR_DIRECTOR, HR_MANAGER, EMPLOYEE_RELATIONS_DIRECTOR,
    EMPLOYEE_RELATIONS_MANAGER and EMPLOYEE_RELATIONS_SPECIALIST as
    five single-purpose static roles granting only
    hr:employee_relation:write. Static policy proves no possession,
    membership, HTTP, payroll or financial execution authority.
    2026-10-02 v1.33.0-L10A2R-C4D6E-A3-P1B-LEGAL-EVIDENCE-CLEANUP-AUTHORITY-PARTNER-GRANT
    grants legal_operations:evidence_cleanup:authorize exactly to LEGAL_PARTNER
    as static policy vocabulary for the later separately certified Legal
    Evidence cleanup actor/command authorization gate. No Attorney, Paralegal,
    Secretary, Finance, Sheriff, Deputy, Legal Client, enterprise, audit,
    service, provider or sovereign role receives the grant. Static role policy
    does not prove ACTIVE assignment, ACTIVE tenant membership, business-role
    eligibility, A2 cleanup-authorization binding, provider mutation, object
    deletion, cleanup execution, payment execution or settlement truth.
    2026-09-29 v1.32.0-L10A3B-LEGAL-EVIDENCE-PARTNER-GRANT grants
    legal_operations:evidence:write exactly to LEGAL_PARTNER for the bounded
    authenticated Legal evidence-ingest path. No Attorney, Paralegal,
    Secretary, Finance, Sheriff, Deputy, Legal Client, enterprise, audit,
    service, provider or sovereign role receives the grant. Static grant
    policy remains non-possessory and does not prove ACTIVE membership,
    business-role eligibility, matter/document scope, ProcessDocument/custody,
    Court/Court Online filing, AI authority or financial execution.
    2026-09-28 v1.32.0-L10A3B-LEGAL-EVIDENCE-PARTNER-GRANT adds dedicated
    tenant_branding read/profile/asset permissions to ENTERPRISE_ADMIN and
    read-only status visibility to AUDITOR. No subscription:manage reuse or
    financial authority is introduced.
    2026-09-28 v1.30.0-L9C11-P21B-FIRM-REPRESENTATION-DECISION-GRANTS grants
    legal_operations:matter_representation_firm_decision:write exactly to
    LEGAL_PARTNER and LEGAL_ATTORNEY. Static grants remain non-possessory and
    do not prove membership, assignment, currentness, Representation, Court or
    financial authority.
    2026-09-27 v1.29.0-L9C1-ENGAGEMENT-FIRM-DECISION-GRANTS grants the exact
    legal_operations:matter_engagement_firm_decision:write permission to
    LEGAL_PARTNER and LEGAL_ATTORNEY only. Static grants remain
    non-possessory and do not establish operation eligibility, operation
    binding, firm-decision issuance, Engagement formation, Representation,
    Court, or financial authority.
    2026-09-27 v1.28.0-L9B10-P5-MANDATE-ACKNOWLEDGMENT-GRANTS grants the
    dedicated legal_operations:matter_mandate_acknowledgment:write permission
    exactly to LEGAL_PARTNER and LEGAL_ATTORNEY. Static grants remain
    non-possessory and do not prove membership, assignment, mandate scope,
    engagement, representation or financial authority.
    2026-09-26 v1.27.0-L9A4-P2B3-MATTER-ACCEPTANCE-APPROVAL-GRANTS grants
    matter-acceptance-instrument approval exactly to LEGAL_PARTNER and
    LEGAL_ATTORNEY. Static grants do not prove assignment, membership, scope,
    approval currentness, client acceptance, representation or finance.
    2026-09-26 v1.26.0-L9A3-CLIENT-ACCEPTANCE-GRANTS grants
    legal_operations:client_acceptance:write exactly to LEGAL_CLIENT for
    server-composed own-tenant client-acceptance evidence. All law-firm,
    sheriff/deputy, finance, enterprise, audit, system, service and provider
    roles remain excluded; static policy never proves assignment, membership,
    matter scope, engagement, representation, Court, payment, execution or
    settlement authority.
    2026-09-25 v1.25.0-L8-8I-CONFLICT-REVIEW-GRANTS grants
    legal_operations:conflict_review:write exactly to LEGAL_PARTNER and
    LEGAL_ATTORNEY for future server-authorized human conflict-review
    determination composition. LEGAL_PARALEGAL, LEGAL_SECRETARY, LEGAL_FINANCE,
    LEGAL_CLIENT, SHERIFF, DEPUTY, ENTERPRISE_ADMIN, AUDITOR, system, service,
    provider and sovereign roles remain excluded. Static role policy still does
    not prove current assignment, ACTIVE tenant membership, eligible business
    role, durable screening evidence, reviewer authorization, conflict finding,
    waiver, ethical wall, recusal, engagement, representation, payment,
    execution or settlement authority.
    2026-09-23 v1.24.0-L8-7D2-CLIENT-MATTER-READ-GRANT grants
    legal_operations:client_matter:read exactly to LEGAL_CLIENT for the future
    explicitly-bound client matter projection. No law-firm, sheriff, deputy,
    finance, enterprise, audit, system, service, or provider role receives the
    grant. Static policy still does not prove current assignment, ACTIVE
    membership, ACTIVE visibility binding, matter scope, HTTP access, service,
    billing, payment, execution, or settlement authority.
    2026-09-23 v1.23.0-L8-7C2-CLIENT-VISIBILITY-WRITE-GRANTS grants
    legal_operations:client_visibility:write only to LEGAL_PARTNER,
    LEGAL_ATTORNEY, and LEGAL_PARALEGAL for future L8-7 grant/revoke
    provisioning. LEGAL_SECRETARY, LEGAL_FINANCE, LEGAL_CLIENT, SHERIFF,
    DEPUTY, ENTERPRISE_ADMIN, AUDITOR, system, service and provider roles remain
    excluded. Static grant policy does not prove current assignment, membership,
    target-client eligibility, CaseMatter visibility, client read, service,
    billing, payment, execution or settlement authority.
    2026-09-23 v1.22.0-L8-6C-DEPUTY-PERSONAL-QUEUE-IAM-GRANTS grants
    legal_operations:deputy_queue:read only to DEPUTY for binding-scoped
    personal active-work projection. SHERIFF retains the distinct tenant-wide
    legal_operations:queue:read permission and receives no deputy-personal
    impersonation capability.
    2026-09-23 v1.21.0-L8-6A-SHERIFF-QUEUE-READ-IAM-GRANTS grants
    legal_operations:queue:read only to SHERIFF for own-tenant certified
    operational-queue projection; DEPUTY and every other role remain excluded.
    2026-09-23 v1.20.0-L8-3-LEGAL-OPERATIONS-RECEIPT-IAM-GRANTS grants
    legal_operations:receipt:write only to SHERIFF; legal-practice, deputy,
    client, enterprise, service, and system roles remain excluded.
    2026-09-23 v1.19.0-L8-1-LEGAL-OPERATIONS-DIRECTORY-IAM-GRANTS grants
    legal_operations:directory:write only to the SHERIFF authorization role;
    partner, attorney, paralegal, secretary, finance, deputy, client, general
    enterprise, service, and system roles remain excluded.
    2026-09-17 v1.18.0-C1E-R1 grants legal-advisory generate/read only to
    the seven approved tenant legal roles.
    2026-09-17 v1.17.0-C1C-R1 grants the dedicated legal-services execution
    permission to the approved legal, sheriff, deputy, and enterprise roles.
    2026-09-16 v1.16.0-C1B-R2 grants reasoning execution only to the
    enterprise administrator role; provider/model authority remains server-owned.
    2026-09-15 v1.15.0-L7B-WILSY-AI-LEGAL-TOOL-GRANTS adds the dedicated
    own-tenant Legal Tool Gateway read grant to seven legal roles; clients
    remain excluded and Kennel financial execution is unchanged.
    2026-09-15 v1.14.0-L7B-LEGAL-OPERATIONS-IAM-GRANTS adds least-privilege
    field-service outcome and return grants to the published legal roles;
    Kennel financial execution stays outside this map.
    2026-09-15 v1.13.0-L7A-LEGAL-OPERATIONS-IAM-GRANTS adds bounded
    legal-practice authorization-role grants; Kennel financial execution stays
    outside this map.
    2026-09-13 v1.12.0-M14-P2-BILLING-INTELLIGENCE-EVIDENCE-READ-GRANTS
    grants the read-only billing-intelligence evidence permission exactly to
    ENTERPRISE_ADMIN and AUDITOR; no assignment, cross-tenant, quota,
    commercial, or financial authority is introduced.
    2026-09-13 v1.11.0-M13-P6D-WILSY-AI-CAPACITY-READ-GRANTS grants the
    read-only WILSY AI usage-capacity evidence permission exactly to
    ENTERPRISE_ADMIN and AUDITOR; no assignment, cross-tenant, quota,
    commercial, or financial authority is introduced.
    2026-09-10 v1.10.0-M11-R8-R3B-P8-P3D-P4A adds exactly four
    credential-security permissions to the existing INBOUND_PROVIDER_SECURITY_ADMIN;
    no new role and no unrelated grant changes.
    2026-09-09 v1.9.0-M11-R8-R3B-P8-P3B-I2-R3 adds only the bounded
    remediation permission to the existing INBOUND_PROVIDER_SECURITY_ADMIN;
    no new role or broader lifecycle authority is introduced.
    2026-09-09 v1.8.0-M11-R8-R3B-P8-P3A adds four dedicated least-privilege
    inbound merchant-configuration/provider-policy administration roles;
    existing roles and grants remain unchanged.
    2026-09-09 v1.7.0-M11-R8-R3B-P6A adds only the dedicated
    INBOUND_COLLECTION_AUTHORIZATION_ADMIN grant for the exact inbound
    collection authorization-request privilege.
    2026-09-04 runtime VERSION is the canonical policy provenance source for
    trusted authorization-evidence capture; no grant semantics changed.
    2026-09-04 v1.4.0-PLATFORM-BILLING-RELEASE-GRANTS grants
    platform_billing:release only to ENTERPRISE_ADMIN.
    2026-09-03 v1.3.0-PLAN-PERMISSION-GRANTS grants plan:read to
    ENTERPRISE_ADMIN and AUDITOR, plan:manage only to ENTERPRISE_ADMIN,
    and grants neither capability to SERVICE_WORKER or SOVEREIGN_ARCHITECT.
    v1.2.0-SUBSCRIPTION-PERMISSION-GRANTS grants subscription:read to
    ENTERPRISE_ADMIN and AUDITOR, subscription:manage only to
    ENTERPRISE_ADMIN, and grants neither capability to SERVICE_WORKER or
    SOVEREIGN_ARCHITECT.
    v1.1.0-WILSY-TENANT-PERMISSION-GRANTS migrated the canonical tenant
    profile, membership and role-assignment permissions.

"""

from __future__ import annotations

from collections.abc import Iterable


VERSION = "v1.81.0-HR-PRACTICE-RECOVERY-ROLE"


ROLE_PERMISSIONS_MAP: dict[str, list[str]] = {
    "SOVEREIGN_ARCHITECT": [
        "kernel:read",
        "kernel:write",
        "governance:evaluate",
        "artifacts:read",
    ],
    "ENTERPRISE_ADMIN": [
        "kernel:read",
        "governance:evaluate",
        "artifacts:read",
        "tenant:profile:read",
        "tenant:profile:write",
        "tenant:lifecycle:archive",
        "tenant:membership:read",
        "tenant:membership:write",
        "tenant:role_assignment:read",
        "tenant:role_assignment:write",
        "subscription:read",
        "subscription:manage",
        "plan:read",
        "plan:manage",
        "wilsy_ai:usage_capacity:read",
        "billing_intelligence:evidence:read",
        "billing_dunning:projection:read",
        "billing_dunning:projection:evaluate",
        "platform_billing:release",
        "tenant:business_role:read",
        "tenant:business_role:write",
        "telemetry:event:write",
        "tenant_branding:read",
        "tenant_branding:profile:manage",
        "tenant_branding:asset:manage",
        "legal_operations:operating_model:manage",
        "crm:lead:create",
        "crm:lead:read",
        "crm:email_template:create",
        "crm:email_template:read",
        "crm:email_template:revise",
        "crm:email_template:archive",
        "crm:email_template:copy",
        "crm:email_template:share",
        "legal_operations:workflow_activation:manage",
        "operations:work_item:read",
        "operations:work_item:create",
        "operations:work_item:complete",
        "intelligence:work_item:read",
        "intelligence:work_item:create",
        "intelligence:work_item:complete",
    ],
    "AUDITOR": [
        "kernel:read",
        "artifacts:read",
        "governance:read",
        "audit:read",
        "tenant:profile:read",
        "tenant:membership:read",
        "tenant:role_assignment:read",
        "subscription:read",
        "plan:read",
        "wilsy_ai:usage_capacity:read",
        "billing_intelligence:evidence:read",
        "billing_dunning:projection:read",
        "tenant:business_role:read",
        "tenant_branding:read",
        "crm:lead:read",
        "crm:email_template:read",
        "operations:work_item:read",
        "intelligence:work_item:read",
    ],
    # Tenant-scoped owner workspace authority only; never a platform administrator.
    # Business-role eligibility and ACTIVE membership remain separate conjuncts.
    "TENANT_OWNER": [
        "subscription:read",
        "crm:work_item:read",
        "crm:work_item:create",
        "crm:work_item:update",
        "crm:work_item:complete",
        "operations:work_item:read",
        "operations:work_item:create",
        "operations:work_item:complete",
        "intelligence:work_item:read",
        "intelligence:work_item:create",
        "intelligence:work_item:complete",
    ],
    "LEGAL_PARTNER": [
        "legal_operations:instruction:read",
        "legal_operations:instruction:write",
        "legal_operations:matter_deadline:read",
        "legal_operations:matter_deadline:write",
        "legal_operations:evidence:write",
        "legal_operations:evidence_cleanup:authorize",
        "legal_operations:notification_recipient_binding:write",
        "legal_operations:client_visibility:write",
        "legal_operations:conflict_review:write",
        "legal_operations:matter_acceptance_instrument_approval:write",
        "legal_operations:matter_acceptance_instrument:write",
        "legal_operations:matter_mandate_acknowledgment:write",
        "legal_operations:matter_engagement_firm_decision:write",
        "legal_operations:matter_representation_firm_decision:write",
        "legal_operations:allocation:read",
        "legal_operations:allocation:write",
        "legal_operations:attempt:read",
        "legal_operations:return:read",
        "legal_operations:billing:read",
        "legal_operations:invoice:read",
        "legal_operations:matter_workflow:read",
        "legal_operations:matter_workflow:instantiate",
        "legal_operations:matter_workflow:transition",
        "legal_operations:work_item:read",
        "legal_operations:work_item:write",
        "legal_operations:productive_work:read",
    ],
    "LEGAL_ATTORNEY": [
        "legal_operations:notification_recipient_binding:write",
        "legal_operations:instruction:read",
        "legal_operations:instruction:write",
        "legal_operations:matter_deadline:read",
        "legal_operations:matter_deadline:write",
        "legal_operations:client_visibility:write",
        "legal_operations:conflict_review:write",
        "legal_operations:matter_acceptance_instrument_approval:write",
        "legal_operations:matter_acceptance_instrument:write",
        "legal_operations:matter_mandate_acknowledgment:write",
        "legal_operations:matter_engagement_firm_decision:write",
        "legal_operations:matter_representation_firm_decision:write",
        "legal_operations:allocation:read",
        "legal_operations:allocation:write",
        "legal_operations:attempt:read",
        "legal_operations:return:read",
        "legal_operations:billing:read",
        "legal_operations:invoice:read",
        "legal_operations:matter_workflow:read",
        "legal_operations:matter_workflow:instantiate",
        "legal_operations:matter_workflow:transition",
        "legal_operations:work_item:read",
        "legal_operations:work_item:write",
        "legal_operations:productive_work:read",
    ],
    "LEGAL_PARALEGAL": [
        "legal_operations:instruction:read",
        "legal_operations:instruction:write",
        "legal_operations:matter_deadline:read",
        "legal_operations:matter_deadline:write",
        "legal_operations:client_visibility:write",
        "legal_operations:allocation:read",
        "legal_operations:allocation:write",
        "legal_operations:attempt:read",
        "legal_operations:return:read",
        "legal_operations:invoice:read",
        "legal_operations:matter_workflow:read",
        "legal_operations:work_item:read",
        "legal_operations:productive_work:read",
    ],
    "LEGAL_SECRETARY": [
        "legal_operations:instruction:read",
        "legal_operations:matter_deadline:read",
        "legal_operations:allocation:read",
        "legal_operations:attempt:read",
        "legal_operations:return:read",
        "legal_operations:invoice:read",
        "legal_operations:matter_workflow:read",
        "legal_operations:work_item:read",
        "legal_operations:productive_work:read",
    ],
    "LEGAL_FINANCE": [
        "legal_operations:billing:read",
        "legal_operations:invoice:read",
    ],
    "SHERIFF": [
        "legal_operations:directory:write",
        "legal_operations:receipt:write",
        "legal_operations:queue:read",
        "legal_operations:allocation:read",
        "legal_operations:allocation:write",
        "legal_operations:attempt:read",
        "legal_operations:attempt:write",
        "legal_operations:return:read",
    ],
    "DEPUTY": [
        "legal_operations:deputy_queue:read",
        "legal_operations:attempt:read",
        "legal_operations:attempt:write",
        "legal_operations:return:read",
    ],
    "LEGAL_CLIENT": [
        "legal_operations:invoice:read",
        "legal_operations:client_matter:read",
        "legal_operations:client_acceptance:write",
    ],
    "SERVICE_WORKER": [
        "artifacts:write",
        "events:publish",
    ],
    "PLATFORM_BILLING_PROVIDER_POLICY_ADMIN": [
        "platform_billing:provider_policy:admin",
    ],
    "ACCOUNTS_PAYABLE_PROVIDER_POLICY_ADMIN": [
        "accounts_payable:provider_policy:admin",
    ],
    "INBOUND_COLLECTION_AUTHORIZATION_ADMIN": [
        "inbound_collection:authorization:create",
    ],
    "INBOUND_MERCHANT_CONFIGURATION_ADMIN": [
        "inbound_merchant_configuration:register",
        "inbound_merchant_configuration:lifecycle",
    ],
    "INBOUND_PROVIDER_SECURITY_ADMIN": [
        "inbound_merchant_configuration:security",
        "inbound_merchant_configuration:remediate",
        "inbound_provider_policy:emergency_disable",
        "inbound_provider_credential_security:eligibility_issue",
        "inbound_provider_credential_security:revoke",
        "inbound_provider_credential_security:compromise",
        "inbound_provider_credential_security:rotate",
    ],
    "INBOUND_PROVIDER_POLICY_ADMIN": [
        "inbound_provider_policy:author",
    ],
    "INBOUND_PROVIDER_POLICY_ACTIVATION_ADMIN": [
        "inbound_provider_policy:activate",
        "inbound_provider_policy:deactivate",
    ],

}


# P0-C12E4B3B EmployeeRelation formal-write authorization roles.
# Static grants do not establish possession, membership,
# business-role eligibility, HTTP authority, payroll execution,
# payment execution, or settlement authority.
for _hr_role_name in (
    "HR_DIRECTOR",
    "HR_MANAGER",
    "EMPLOYEE_RELATIONS_DIRECTOR",
    "EMPLOYEE_RELATIONS_MANAGER",
    "EMPLOYEE_RELATIONS_SPECIALIST",
):
    ROLE_PERMISSIONS_MAP[_hr_role_name] = [
        "hr:employee_relation:write",
        "hr:employee_directory:read",
    ]


# Headcount governance separates requisition initiation from decision authority.
# HR18 separates budget maker, Finance controller, and hiring checker.
# These static grants never assign the role to a principal.
ROLE_PERMISSIONS_MAP["TENANT_OWNER"].append("hr:offer_budget:prepare")
ROLE_PERMISSIONS_MAP["OFFER_FINANCE_CONTROLLER"] = [
    "hr:offer_budget:authorize",
    "hr:offer_finance:review",
]

ROLE_PERMISSIONS_MAP["HR_MANAGER"].append("hr:headcount_requisition:create")
ROLE_PERMISSIONS_MAP["HR_MANAGER"].append("hr:headcount_requisition:read")
ROLE_PERMISSIONS_MAP["HR_MANAGER"].extend([
    "hr:hiring_candidate:read", "hr:hiring_candidate:profile_read", "hr:hiring_candidate:create",
    "hr:hiring_candidate:transition", "hr:hiring_offer:read",
    "hr:hiring_offer:create", "hr:hiring_offer:submit", "hr:hiring_offer:send",
    "hr:interview_calendar:read", "hr:interview_calendar:manage",
])
ROLE_PERMISSIONS_MAP["HR_DIRECTOR"].extend([
    "hr:hiring_candidate:practice_identity_recover",
    "hr:hiring_candidate:read", "hr:hiring_candidate:profile_read", "hr:hiring_offer:read",
    "hr:hiring_offer:decide", "hr:hiring_offer:accept",
    "hr:interview_calendar:read", "hr:interview_calendar:manage",
])
ROLE_PERMISSIONS_MAP["HR_DIRECTOR"].extend([
    "hr:headcount_requisition:read",
    "hr:headcount_requisition:decide",
])

# Organization proposals are distinct from employee admission and headcount.
# An HR Director may propose but cannot approve their own proposal; independent
# current principal/role/tenant permissions and CAS state checks remain required.
ROLE_PERMISSIONS_MAP["HR_MANAGER"].append("hr:organization:read")
ROLE_PERMISSIONS_MAP["HR_MANAGER"].append("hr:organization:create")
ROLE_PERMISSIONS_MAP["HR_DIRECTOR"].extend([
    "hr:organization:read",
    "hr:organization:create",
    "hr:organization:decide",
])

# Candidate evidence bytes are a separate permission boundary from lifecycle
# commands: HR Manager uploads/reads; HR Director reads only.
ROLE_PERMISSIONS_MAP["HR_MANAGER"].extend([
    "hr:hiring_candidate_evidence:upload",
    "hr:hiring_candidate_evidence:read",
])
ROLE_PERMISSIONS_MAP["HR_DIRECTOR"].append("hr:hiring_candidate_evidence:read")


# WILSY platform-employer static possession vocabulary. These grants are only
# available to exact permission-assignment governance; the authorization
# composer confines use to the canonical WILSY company tenant. Maker/decider
# separation follows existing HR Manager, HR Director and tenant-owner roles.
ROLE_PERMISSIONS_MAP["HR_MANAGER"].extend((
    "platform_employer:candidate_capacity:propose",
    "platform_employer:employee_directory:read",
    "platform_employer:headcount_requisition:read",
    "platform_employer:headcount_requisition:create",
    "platform_employer:organization:read",
    "platform_employer:organization:create",
    "platform_employer:hiring_candidate:read",
    "platform_employer:hiring_candidate:profile_read",
    "platform_employer:hiring_candidate:create",
    "platform_employer:hiring_candidate:transition",
    "platform_employer:interview_calendar:read",
    "platform_employer:interview_calendar:manage",
    "platform_employer:hiring_candidate_evidence:upload",
    "platform_employer:hiring_candidate_evidence:read",
    "platform_employer:hiring_offer:read",
    "platform_employer:hiring_offer:create",
    "platform_employer:hiring_offer:submit",
    "platform_employer:hiring_offer:send",
))
ROLE_PERMISSIONS_MAP["HR_DIRECTOR"].extend((
    "platform_employer:candidate_capacity:decide",
    "platform_employer:employee_directory:read",
    "platform_employer:headcount_requisition:read",
    "platform_employer:headcount_requisition:decide",
    "platform_employer:organization:read",
    "platform_employer:organization:create",
    "platform_employer:organization:decide",
    "platform_employer:hiring_candidate:read",
    "platform_employer:hiring_candidate:profile_read",
    "platform_employer:interview_calendar:read",
    "platform_employer:interview_calendar:manage",
    "platform_employer:hiring_candidate_evidence:read",
    "platform_employer:hiring_offer:read",
    "platform_employer:hiring_offer:decide",
))
# Canonical-WILSY employer Owner possession only; no paying-tenant grant.
# A unique active Founder designation and tenant_owner selected capacity are
# revalidated by the source router. This is NOT a bypass of durable assignment.
ROLE_PERMISSIONS_MAP["TENANT_OWNER"].extend((
    "hr:workforce_overview:read",
    "platform_employer:workforce_overview:read",
    "platform_employer:headcount_requisition:read",
    "platform_employer:headcount_requisition:decide",
    "platform_employer:hiring_offer:sign",
    "platform_employer:corporate_evidence:read",
    "platform_employer:corporate_evidence:upload",
))

# Independent corporate-evidence reviewer is not the Founder and does not own
# upload or employee admission. This role only defines possible permission
# possession; separate tenant IAM assignment and eligible capacity are required.
ROLE_PERMISSIONS_MAP["PLATFORM_CORPORATE_EVIDENCE_REVIEWER"] = [
    "platform_employer:corporate_evidence:review",
]

# Employee admission is an independently assigned, single-purpose role. The
# shared tenant authorization composer still requires exact WILSY scope, active
# membership, a separately eligible employer business role, and an operation
# binding; none of those facts or assignments is created by this definition.
ROLE_PERMISSIONS_MAP["PLATFORM_EMPLOYEE_ADMISSION_OFFICER"] = [
    "platform_employer:employee_admission:create",
]

# Employee principal marker: no HR, finance, directory or administrative grants.
ROLE_PERMISSIONS_MAP["EMPLOYEE"] = []


# P0-C12F7B sensitivity-specific single-purpose HR document grants.
_HR_DOCUMENT_AUTH_ROLE_PERMISSIONS = {
    "HR_DOCUMENT_STANDARD_EMPLOYMENT_WRITE":
        "hr:document:standard_employment:write",
    "HR_DOCUMENT_STANDARD_EMPLOYMENT_READ":
        "hr:document:standard_employment:read",
    "HR_DOCUMENT_EMPLOYEE_RELATIONS_RESTRICTED_WRITE":
        "hr:document:employee_relations_restricted:write",
    "HR_DOCUMENT_EMPLOYEE_RELATIONS_RESTRICTED_READ":
        "hr:document:employee_relations_restricted:read",
    "HR_DOCUMENT_PERFORMANCE_RESTRICTED_WRITE":
        "hr:document:performance_restricted:write",
    "HR_DOCUMENT_PERFORMANCE_RESTRICTED_READ":
        "hr:document:performance_restricted:read",
    "HR_DOCUMENT_HIGHLY_SENSITIVE_HEALTH_WRITE":
        "hr:document:highly_sensitive_health:write",
    "HR_DOCUMENT_HIGHLY_SENSITIVE_HEALTH_READ":
        "hr:document:highly_sensitive_health:read",
    "HR_DOCUMENT_HIGHLY_SENSITIVE_IDENTITY_WRITE":
        "hr:document:highly_sensitive_identity:write",
    "HR_DOCUMENT_HIGHLY_SENSITIVE_IDENTITY_READ":
        "hr:document:highly_sensitive_identity:read",
    "HR_DOCUMENT_SEPARATION_RESTRICTED_WRITE":
        "hr:document:separation_restricted:write",
    "HR_DOCUMENT_SEPARATION_RESTRICTED_READ":
        "hr:document:separation_restricted:read",
    "HR_DOCUMENT_GENERAL_WRITE":
        "hr:document:general:write",
    "HR_DOCUMENT_GENERAL_READ":
        "hr:document:general:read",
}

for (
    _hr_document_auth_role,
    _hr_document_permission,
) in _HR_DOCUMENT_AUTH_ROLE_PERMISSIONS.items():
    ROLE_PERMISSIONS_MAP[
        _hr_document_auth_role
    ] = [
        _hr_document_permission
    ]


for _role_name in ("LEGAL_PARTNER", "LEGAL_ATTORNEY", "LEGAL_PARALEGAL", "LEGAL_SECRETARY"):
    ROLE_PERMISSIONS_MAP[_role_name].append("legal_operations:work_item:complete")
ROLE_PERMISSIONS_MAP["LEGAL_PARTNER"].append(
    "legal_operations:practitioner_matter_binding:provision"
)
for _role_name in ("LEGAL_PARTNER", "LEGAL_ATTORNEY", "LEGAL_PARALEGAL", "LEGAL_SECRETARY", "SHERIFF", "DEPUTY"):
    ROLE_PERMISSIONS_MAP[_role_name].append("legal_operations:return:write")
for _role_name in ("SHERIFF", "DEPUTY"):
    ROLE_PERMISSIONS_MAP[_role_name].append("legal_operations:attempt_outcome:write")
for _role_name in ("LEGAL_PARTNER", "LEGAL_ATTORNEY", "LEGAL_PARALEGAL", "LEGAL_SECRETARY", "LEGAL_FINANCE", "SHERIFF", "DEPUTY"):
    ROLE_PERMISSIONS_MAP[_role_name].append("wilsy_ai:legal_tool:read")
for _role_name in ("ENTERPRISE_ADMIN",):
    ROLE_PERMISSIONS_MAP[_role_name].append("wilsy_ai:reasoning:execute")
ROLE_PERMISSIONS_MAP["ENTERPRISE_ADMIN"].append(
    "tenant_product_entitlement:issue"
)
for _role_name in ("LEGAL_PARTNER", "LEGAL_ATTORNEY", "LEGAL_PARALEGAL", "LEGAL_SECRETARY", "LEGAL_FINANCE", "SHERIFF", "DEPUTY", "ENTERPRISE_ADMIN"):
    ROLE_PERMISSIONS_MAP[_role_name].append("wilsy_ai:legal_services:execute")
for _role_name in ("LEGAL_PARTNER", "LEGAL_ATTORNEY", "LEGAL_PARALEGAL", "LEGAL_SECRETARY", "LEGAL_FINANCE", "SHERIFF", "DEPUTY"):
    ROLE_PERMISSIONS_MAP[_role_name].extend(("wilsy_ai:legal_advisory:generate", "wilsy_ai:legal_advisory:read"))


# R59: bounded reassignment permission possession only.
for _reassign_auth_role in ("LEGAL_PARTNER", "LEGAL_ATTORNEY"):
    ROLE_PERMISSIONS_MAP[_reassign_auth_role].append("legal_operations:work_item:reassign")

def get_permissions_for_roles(
    roles: Iterable[str],
) -> list[str]:
    """Expand defined roles deterministically without proving possession."""
    if isinstance(roles, (str, bytes)):
        return []

    permissions: set[str] = set()

    for role in roles:
        if isinstance(role, str):
            permissions.update(
                ROLE_PERMISSIONS_MAP.get(
                    role,
                    (),
                )
            )

    return sorted(permissions)


def get_roles_granting_permission(
    permission: str,
) -> tuple[str, ...]:
    """Return roles whose static definition grants one exact permission."""
    if (
        not isinstance(permission, str)
        or not permission
    ):
        return ()

    return tuple(
        sorted(
            role
            for role, grants
            in ROLE_PERMISSIONS_MAP.items()
            if permission in grants
        )
    )


__all__ = [
    "ROLE_PERMISSIONS_MAP",
    "VERSION",
    "get_permissions_for_roles",
    "get_roles_granting_permission",
]

# P47-R87: committed P9-R103 Partner-only static issuer grant.
ROLE_PERMISSIONS_MAP["LEGAL_PARTNER"].append("legal_operations:practitioner_matter_access_policy:issue")

# P47-R94: assignment mutation is a distinct Partner/Attorney authority.
for _role_name in ("LEGAL_PARTNER", "LEGAL_ATTORNEY"):
    ROLE_PERMISSIONS_MAP[_role_name].append(
        "legal_operations:work_assignment:write"
    )

# P47-R95-G30 — static Partner grant only, not current possession.
ROLE_PERMISSIONS_MAP["LEGAL_PARTNER"].append(
    "legal_operations:operational_matter_access:issue"
)



# Owner-commercial work queue: static possession vocabulary only.
# Current ACTIVE assignment, tenant membership and business-role eligibility
# remain conjunctive requirements in tenant_authorization.
ROLE_PERMISSIONS_MAP["ENTERPRISE_ADMIN"].extend([
    "crm:work_item:read",
    "crm:work_item:create",
    "crm:work_item:update",
    "crm:work_item:complete",
])
ROLE_PERMISSIONS_MAP["AUDITOR"].append("crm:work_item:read")
# Module task assignment, reassignment and revocation remain independent
# static privileges. Manager business eligibility does not grant possession.
# Neither role may infer a worker relationship or bypass module source CAS.
for _module_delegation_role in ("TENANT_OWNER", "ENTERPRISE_ADMIN"):
    for _module_name in ("operations", "intelligence"):
        ROLE_PERMISSIONS_MAP[_module_delegation_role].extend((
            f"{_module_name}:work_item:assign",
            f"{_module_name}:work_item:reassign",
            f"{_module_name}:work_item:revoke",
        ))

# Independent delegation privilege; update/complete do not imply reassignment.
for _reassignment_role in ("TENANT_OWNER", "ENTERPRISE_ADMIN"):
    ROLE_PERMISSIONS_MAP[_reassignment_role].append("crm:work_item:reassign")


# Commercial agreement operations are owner-commercial only. Execution still
# requires verified evidence and the authenticated principal to be the signatory;
# activation remains a separate permission and product issuance authorization.
ROLE_PERMISSIONS_MAP["TENANT_OWNER"].extend([
    "tenant:commercial_agreement:read",
    "tenant:commercial_agreement:draft:create",
    "tenant:commercial_agreement:execute",
    "tenant:commercial_agreement:activate",
])
ROLE_PERMISSIONS_MAP["ENTERPRISE_ADMIN"].extend([
    "tenant:commercial_agreement:read",
    "tenant:commercial_agreement:draft:create",
    "tenant:commercial_agreement:execute",
    "tenant:commercial_agreement:activate",
])
ROLE_PERMISSIONS_MAP["AUDITOR"].append("tenant:commercial_agreement:read")


# POS static possession is deliberately limited to the canonical tenant-owner
# authorization role. It does not create any per-location assignment.
ROLE_PERMISSIONS_MAP["TENANT_OWNER"].extend((
    "pos:location_assignment:manage", "pos:sale:read", "pos:sale:create",
    "pos:tender:create", "pos:cash:record", "pos:return:create", "pos:refund:create",
    "pos:payment:authorize",
))


# POS_OPERATOR is a tenant-scoped cashier/operator authorization role. It has
# no authority to create or revoke location assignments and no financial
# execution or settlement permissions.
ROLE_PERMISSIONS_MAP["POS_OPERATOR"] = [
    "pos:sale:read", "pos:sale:create", "pos:tender:create",
    "pos:cash:record", "pos:return:create", "pos:refund:create",
    "pos:inventory:read", "pos:shift:open", "pos:shift:read", "pos:shift:close",
]


# POS procurement is a separately assignable maker/receiver role. It cannot
# approve purchase orders or execute payments; owner-checker remains distinct.
ROLE_PERMISSIONS_MAP["POS_PROCUREMENT_OPERATOR"] = [
    "pos:inventory:read",
    "pos:procurement:purchase_order:create",
    "pos:procurement:goods_receipt:post",
]

# Institutional signer governance is restricted to the tenant-owner authorization
# role. Two-person approval is enforced by the durable signer registry.
ROLE_PERMISSIONS_MAP["TENANT_OWNER"].extend((
    "security:institutional_signer:enroll",
    "security:institutional_signer:approve",
    "security:institutional_signer:revoke",
))


# The tenant owner may request a signature manifest; cryptographic signature
# verification and active signer enrollment remain mandatory at acceptance.
ROLE_PERMISSIONS_MAP["TENANT_OWNER"].append("hr:hiring_offer:sign")

# Company-document reading is a narrowly scoped existing ENTERPRISE_ADMIN
# permission. The central composer enforces the canonical WILSY tenant fence,
# current ACTIVE identity/membership/assignment and an eligible business role.
# It creates no assignment and grants neither draft review nor lifecycle rights.
ROLE_PERMISSIONS_MAP["ENTERPRISE_ADMIN"].append(
    "company_operating_document:read"
)

# These are separately assignable authorization roles, not business capacities.
# They remain necessary for non-administrator reader, author and publisher paths.
ROLE_PERMISSIONS_MAP["COMPANY_DOCUMENT_READER"] = ["company_operating_document:read"]
ROLE_PERMISSIONS_MAP["COMPANY_DOCUMENT_AUTHOR"] = [
    "company_operating_document:read", "company_operating_document:author",
]
ROLE_PERMISSIONS_MAP["COMPANY_DOCUMENT_PUBLISHER"] = [
    "company_operating_document:read", "company_operating_document:publish",
]

# Projects access is separately assignable through canonical IAM. This dedicated
# role is not attached to an existing role and creates no principal assignment.
ROLE_PERMISSIONS_MAP["PROJECTS_PLATFORM_OWNER"] = [
    "project:read", "project:create", "project:update", "project:archive",
]

# Customer tenant Projects authority is explicit, never inherited from
# TENANT_OWNER, ENTERPRISE_ADMIN, employee roles or the WILSY platform founder.
# Current tenant_owner business capacity, ACTIVE membership, assigned role,
# current product entitlement and router authorization remain mandatory.
ROLE_PERMISSIONS_MAP["PROJECTS_TENANT_OWNER"] = [
    "project:read", "project:create", "project:update", "project:archive",
]

# Reading or contributing to one assigned project requires independent current
# IAM possession and a matching ACTIVE project participation record; none of
# these static definitions grants global Projects owner/list/update access.
ROLE_PERMISSIONS_MAP["PROJECTS_PARTICIPANT_VIEWER"] = [
    "project:participant:read",
]
ROLE_PERMISSIONS_MAP["PROJECTS_PARTICIPANT_CONTRIBUTOR"] = [
    "project:participant:read", "project:participant:contribute",
]

# HR19 selection checker remains distinct from interview reviewer, candidate
# transition and offer approval. Static vocabulary never assigns an actor.
ROLE_PERMISSIONS_MAP["HR_DIRECTOR"].extend((
    "hr:interview_selection:decide",
    "platform_employer:interview_selection:decide",
))

# Customer Success is a distinct role family. Static possession is never
# inherited from CRM, nor is a new principal or tenant membership created.
ROLE_PERMISSIONS_MAP["CUSTOMER_SUCCESS_AGENT"] = [
    "customer_success:case:read",
    "customer_success:case:create",
    "customer_success:case:transition",
]
ROLE_PERMISSIONS_MAP["CUSTOMER_SUCCESS_SUPERVISOR"] = [
    "customer_success:case:read",
    "customer_success:case:create",
    "customer_success:case:transition",
    "customer_success:case:assign",
]
# The Owner may manage own-tenant customer cases only after active IAM and
# independent business-role eligibility are recomposed by EOS.
ROLE_PERMISSIONS_MAP["TENANT_OWNER"].extend((
    "customer_success:case:read",
    "customer_success:case:create",
    "customer_success:case:transition",
    "customer_success:case:assign",
))
ROLE_PERMISSIONS_MAP["ENTERPRISE_ADMIN"].extend((
    "customer_success:case:read",
    "customer_success:case:create",
    "customer_success:case:transition",
    "customer_success:case:assign",
))

# ARTIFACT: tools/eos/auth/roles.py
# VERSION: v1.82.0-POS-PROCUREMENT-ROLE
# AUTHORITY BOUNDARY: static read permission only; current assignment and operation authorization remain separate
# TENANT POSTURE: company-document reading is hard-fenced to the canonical WILSY company tenant after separately governed active assignments
# FAIL-CLOSED POSTURE: unknown, inactive, foreign, unpublished-review, author and publisher paths deny; this definition creates no assignment, route, admission, IAM, payroll, or entitlement authority
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively
# END OF WILSY OS SOVEREIGN ARTIFACT
