"""
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2; ISO 27001.
SECURITY / PRIVACY POSTURE: No credentials or personal information exposed by this metadata repair.
TENANT BOUNDARY: Exact tenant scope, membership and entitlements remain server-governed.
AUTHORITY BOUNDARY: No new IAM, admission, session or business execution authority is created.
FINANCIAL AUTHORITY BOUNDARY: No financial execution; Kennel EOS remains exclusive.
TITLE: WILSY OS Tenant Authorization Composition.
CHANGELOG: v1.78.0-POS-OPERATIONS-BINDINGS binds inventory, procurement and cashier-shift operations to exact tenant permissions without creating assignments.\nCHANGELOG: v1.77.0-HR-PRACTICE-RECOVERY-BINDING binds the independent synthetic recovery decision operation to its exact permission; all current IAM, membership and entitlement checks remain required.
CHANGELOG: v1.76.0-HR21-CALENDAR-RUNTIME-BINDINGS adds dedicated own-principal Google calendar read/manage permission and least-privilege HR role eligibility.
VERSION: v1.78.0-POS-OPERATIONS-BINDINGS
CHANGELOG: v1.76.0-HR21-CALENDAR-RUNTIME-BINDINGS Binds exact canonical WILSY candidate-capacity maker/checker and employee-admission commands to their separate permissions.
AUTHORITY: Read-only composition of current principal, membership, role and permission truth.
CHANGELOG: v1.74.0-OWNER-WORKFORCE-AGGREGATE-BINDING adds an independent aggregate-only Owner operation; all existing directory, applicant, payroll, decision and admission authority remain unchanged.
CHANGELOG: v1.74.0-OWNER-WORKFORCE-AGGREGATE-BINDING registers dedicated tenant and canonical-employer applicant protected-name read operations, with existing exact IAM and HR currentness gates.
EPITOME: Produces deterministic fail-closed tenant authorization decisions,
including the own-tenant WILSY AI usage-capacity and billing-intelligence
evidence read bindings, authenticated field-service command bindings, sheriff
Legal Operations controls, the dedicated law-firm client-visibility
provisioning binding, and the explicit LEGAL_CLIENT matter-projection read
binding, exact WILSY platform-employer tenant restriction, and governed platform-employer operation bindings; it does not mutate or transport.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/auth/tenant_authorization.py
COLLABORATION / OWNERSHIP: Wilson Khanyezi / Wilsy Core Engineering.
CERTIFICATION / UPDATE DATE: 2026-11-17
CHANGELOG: v1.73.0-P0-MODULE-ASSIGNMENT-OPERATION-BINDINGS adds the exact crm_work_item_reassign -> crm:work_item:reassign operation-permission binding, ensuring IAM separately composes ACTIVE tenant, eligible business role and assigned static privilege before permitting a source handoff.
HISTORICAL CHANGELOG: v1.71.0-HR19-INDEPENDENT-INTERVIEW-SELECTION binds separately authorized own-tenant and canonical-employer independent interview selection, without inheriting offer approval or candidate transition.\nHISTORICAL CHANGELOG: v1.70.0-HR18-INDEPENDENT-OFFER-EXCEPTION-BINDINGS maps separately assignable withdraw, expire and rescind operations without granting any current role; current tenant, membership, entitlement and platform-employer fences remain mandatory.
CHANGELOG: v1.69.0-HR16-CORPORATE-EVIDENCE-OPERATION-BINDINGS adds exact documentary read/upload and independent review operation-to-permission bindings under existing canonical-tenant, active membership, selected capacity and assigned IAM checks; no employment admission or self-verification.
CHANGELOG: v1.68.1-ORGANIZATION-CONFIDENTIAL-READ-BINDING adds separately authorized own-tenant and WILSY employer organization proposal read, without inheriting employee-directory or headcount access.
CHANGELOG: v1.68.1-ORGANIZATION-CONFIDENTIAL-READ-BINDING binds own-tenant and canonical platform-employer organization create/decide operations to dedicated exact permissions; current principal, membership, business-role and canonical company-tenant fences remain required. No grants are issued.
CHANGELOG: v1.68.1-ORGANIZATION-CONFIDENTIAL-READ-BINDING maps bounded participant read and contribution
operations to their separate non-inherited IAM permissions. Project record
participation and current membership/entitlement are independently required.
CHANGELOG:
    2026-11-17 v1.68.1-ORGANIZATION-CONFIDENTIAL-READ-BINDING adds exact CRM update
    operation-to-permission mapping. Active principal, exact tenant membership,
    capacity eligibility and assigned static role still govern; no grant,
    transaction, delegated identity or financial execution is introduced.
    2026-11-16 v1.53.0-PROJECTS-PLATFORM-ROLE-TENANT-FENCE limits the separately assignable PROJECTS_PLATFORM_OWNER grant to the canonical WILSY company tenant before reading that assignment. Customer Projects roles remain independent; no permission or entitlement is granted.
    2026-11-13 v1.51.0-COMPANY-DOCUMENT-EXACT-TENANT-BINDING adds independent exact-company document metadata only; all existing employment and other grants, eligibility and operation bindings remain unchanged. No principal assignment is created.
    2026-11-12 v1.50.0-PLATFORM-EMPLOYEE-ADMISSION-BINDING binds the 16
    governed platform-employer operations to exact canonical permission IDs,
    including employee admission. Admission additionally requires the existing
    HR Director business capacity and the separately assigned
    PLATFORM_EMPLOYEE_ADMISSION_OFFICER role. Exact WILSY tenant, active
    membership, principal, assignment and financial gates remain conjunctive.
    Offer acceptance remains unbound; no admission route or command exists.
    2026-11-12 v1.48.0-PLATFORM-EMPLOYER-TENANT-SCOPE-GATE rejects every
    platform_employer permission outside the canonical WILSY company tenant
    before principal, membership, role or permission repository reads. The check
    uses the existing workspace-bootstrap tenant identity and grants no route,
    role, assignment, acceptance, admission, customer entitlement or IAM authority.
    2026-10-21 v1.47.0-R59-P9-REASSIGNMENT-IAM-INTEGRATION
    Exact issuer operation-permission binding; no access read or financial execution.
2026-10-21 v1.45.0-P47-R94-WORK-ASSIGNMENT-IAM-BINDING binds the exact
legal_work_assignment_write operation to legal_operations:work_assignment:write.
Authorization still requires current principal, membership, eligible Partner or
Attorney business role, and an ACTIVE granting role; neighboring work-item
write/completion permissions cannot substitute.
    2026-10-21 v1.44.0-P47-R87-ISSUER-IAM-BINDING
    Integrates verified P9-R103 Partner-only issuer IAM semantics.
    2026-10-20 v1.43.0-P47-R9-BINDING-PROVISION-COMPOSITION
    Adds only own-tenant Partner-only practitioner matter-binding
    provisioning IAM. Active current-truth checks remain mandatory;
    no content, ethical-wall, read or financial authority is granted.
    2026-10-18 v1.42.0-H7F-NOTIFICATION-CONTACT-VERIFICATION-AUTHORIZATION binds legal_notification_contact_verification_write exactly to legal_operations:notification_contact_verification:write while preserving canonical permission metadata, ACTIVE principal, ACTIVE own-tenant membership, exact business-role eligibility, ACTIVE granting-role possession, tenant walls and financial-execution prohibition.
 v1.40.0-P13-R11-MATTER-WORKFLOW-TRANSITION-AUTHORIZATION adds the exact legal matter workflow transition operation-permission binding while preserving existing current-truth, tenant, financial, and role-authority gates;
    2026-10-17 v1.41.0-P14-R20R14-WORK-COMPLETION-AUTHORIZATION-BINDING binds legal_work_item_complete exactly to
    legal_operations:work_item:complete while preserving the existing P13 transition binding
    and all current-truth, tenant, business-role, granting-role and financial gates.
    2026-10-16 v1.40.0-P13-R11-MATTER-WORKFLOW-TRANSITION-AUTHORIZATION binds
    legal_productive_work_read exactly to
    legal_operations:productive_work:read. Authorization remains conjunctive
    across canonical metadata, ACTIVE principal, ACTIVE own-tenant membership,
    exact business-role eligibility and ACTIVE granting-role possession.
    2026-10-13 v1.38.0-CX26-R3 binds legal_operating_model_manage exactly
    to legal_operations:operating_model:manage while preserving conjunctive
    current principal, membership, tenant_admin eligibility, and active
    ENTERPRISE_ADMIN assignment checks.
    2026-10-11 v1.36.0 binds legal_matter_acceptance_instrument_write exactly
    to legal_operations:matter_acceptance_instrument:write.
    2026-10-11 v1.35.0-D3B-AUTH2-MATTER-DEADLINE-OPERATION-BINDING
    binds legal_matter_deadline_read and legal_matter_deadline_write exactly
    to their AUTH1 read and write permissions. Existing conjunctive principal,
    own-tenant ACTIVE membership, AUTH2A eligibility, exact permission, and
    active granting-role checks remain unchanged. No role grant, HTTP,
    cross-tenant, financial, AI, or Kennel authority is introduced.
    2026-10-09 v1.34.0-D22B3-P17-TENANT-PRODUCT-ENTITLEMENT-ISSUANCE-BINDING
    binds tenant_product_entitlement_issue exactly to
    tenant_product_entitlement:issue while preserving conjunctive ACTIVE
    membership, business-role eligibility, assignment and possession checks.
    2026-10-06 v1.33.0-CRM-P9C4-LEAD-AUTHORIZATION-BINDING
    binds crm_lead_create exactly to crm:lead:create and
    crm_lead_read exactly to crm:lead:read in the central tenant
    authorization composition. Authorization remains conjunctive:
    canonical permission metadata, exact operation binding, ACTIVE
    principal, ACTIVE own-tenant membership, eligible tenant business
    role and ACTIVE authorization-role possession are all required.
    No subscription entitlement, quota, AI, transport, persistence,
    cross-tenant or financial execution authority is introduced.
2026-10-04 v1.31.0-P0-C12E4B3B-HR-EMPLOYEE-RELATION-WRITE-AUTHORIZATION-BINDING
binds hr_employee_relation_write exactly to
hr:employee_relation:write. Authorization remains conjunctive across
ACTIVE principal, ACTIVE membership, eligible HR business role,
exact permission-operation pairing and ACTIVE granting role. No
HTTP, payroll, payment or settlement authority is added.
2026-10-02 v1.30.0-L10A2R-C4D6E-A3-P1D-LEGAL-EVIDENCE-CLEANUP-AUTHORIZATION-BINDING
binds legal_evidence_cleanup_authorize exactly to
legal_operations:evidence_cleanup:authorize. Authorization remains conjunctive
across ACTIVE principal, ACTIVE tenant membership, tenant_legal_partner
business-role eligibility, exact canonical permission/operation binding and an
ACTIVE LEGAL_PARTNER assignment. This binding creates actor command-admission
authority only. It does not bind A2 cleanup authorization by itself, mutate a
provider, delete an object, release retention/legal hold, prove cleanup
execution, payment execution or settlement truth.
 2026-10-01 v1.29.0-L10A3D-LEGAL-EVIDENCE-BINDING binds legal_evidence_write exactly to legal_operations:evidence:write for the already-certified Partner-only Legal Evidence capability. Authorization remains conjunctive across ACTIVE principal, ACTIVE membership, tenant_legal_partner eligibility, exact operation-permission pairing, and ACTIVE LEGAL_PARTNER grant. This binding creates no disownership fact, orphan proof, retention conclusion, legal-hold release, cleanup eligibility, provider mutation, deletion authority, payment, execution or settlement authority.
CHANGELOG: 2026-09-28 v1.28.0-L10-P2C4-D21B-BRANDING-BINDING binds the dedicated
tenant_branding read/profile/asset operations to exact own-tenant permissions.
Authorization remains conjunctive across active principal, membership,
business-role eligibility, permission metadata and active granting role; no
profile, asset, browser or financial authority is created.
2026-09-28 v1.27.0-L9C11-P21B-FIRM-REPRESENTATION-DECISION-BINDING binds
legal_matter_representation_firm_decision_write exactly to
legal_operations:matter_representation_firm_decision:write. Authorization
remains conjunctive across ACTIVE principal, membership, eligible legal role,
exact permission and active granting role; no Representation, Court,
professional or financial authority is created.
2026-09-28 v1.26.0-L9C7D-ENGAGEMENT-FIRM-DECISION-BINDING binds
legal_matter_engagement_firm_decision_write exactly to
legal_operations:matter_engagement_firm_decision:write. Existing conjunctive
principal, membership, business-role, permission, and active granting-role
checks remain unchanged; no Engagement issuance, evidence issuance, registry,
Representation, Court, or financial authority is created.
2026-09-27 v1.25.0-L9B10-P5-MANDATE-ACKNOWLEDGMENT-BINDING binds
legal_matter_mandate_acknowledgment_write exactly to
legal_operations:matter_mandate_acknowledgment:write. Authorization remains
conjunctive across ACTIVE principal, ACTIVE membership, eligible legal
business role, exact permission metadata and active granting role. This
binding does not issue acknowledgments or create mandate, engagement,
representation, Court, payment, execution or settlement authority.
2026-09-26 v1.24.0-L9A4-P2B3-MATTER-ACCEPTANCE-APPROVAL-BINDING binds
legal_matter_acceptance_instrument_approval_write exactly to
legal_operations:matter_acceptance_instrument_approval:write.
2026-09-26 v1.23.0-L9A3-CLIENT-ACCEPTANCE-BINDING binds
legal_client_acceptance_write exactly to legal_operations:client_acceptance:write.
Authorization remains conjunctive across ACTIVE principal, ACTIVE membership,
tenant_legal_client business eligibility, exact operation-permission pairing,
and an ACTIVE LEGAL_CLIENT final-role assignment. This binding does not prove
client identity, matter/party scope, engagement, representation, Court,
payment, execution or settlement authority.
2026-09-25 v1.22.0-L8-8I-CONFLICT-REVIEW-BINDING binds
legal_conflict_review_write exactly to legal_operations:conflict_review:write.
Authorization remains conjunctive across ACTIVE principal, ACTIVE membership,
tenant_legal_partner/tenant_legal_attorney business eligibility, the exact
operation-permission pair, and one ACTIVE LEGAL_PARTNER/LEGAL_ATTORNEY granting
role. This binding does not itself prove durable screening/review evidence,
reviewer legal judgment, waiver, ethical wall, recusal, engagement,
representation, payment, execution or settlement authority.
2026-09-23 v1.21.0-L8-7D4-CLIENT-MATTER-READ-BINDING binds
legal_client_matter_read exactly to legal_operations:client_matter:read.
Authorization remains conjunctive across ACTIVE principal, ACTIVE membership,
the tenant_legal_client business role, exact operation-permission pairing, and
an ACTIVE LEGAL_CLIENT final-role assignment. This binding does not itself
prove an ACTIVE client-to-matter visibility relation, expose tenant-wide
matters, or grant sheriff/deputy/internal instruction, service/return evidence,
billing execution, payment, execution, or settlement authority.
2026-09-23 v1.20.0-L8-7C3B-CLIENT-VISIBILITY-WRITE-BINDING binds
legal_client_visibility_write exactly to
legal_operations:client_visibility:write. Authorization remains conjunctive
across ACTIVE principal, ACTIVE membership, one approved law-firm business
role, exact operation-permission binding, and an ACTIVE granting
LEGAL_PARTNER/LEGAL_ATTORNEY/LEGAL_PARALEGAL role assignment. This binding
grants no client read, target-client eligibility, CaseMatter visibility,
service, billing, payment, execution, or settlement authority.
2026-09-23 v1.19.0-L8-6C-DEPUTY-PERSONAL-QUEUE-BINDING binds
legal_deputy_queue_read exactly to legal_operations:deputy_queue:read; current
authorization remains conjunctive across ACTIVE principal, ACTIVE membership,
tenant_deputy business eligibility, and ACTIVE DEPUTY role assignment. This
binding grants no sheriff tenant-wide queue, deputy identity binding, lifecycle
mutation, service, return, billing, AI, execution, or settlement authority.
2026-09-23 v1.18.0-L8-6A-SHERIFF-QUEUE-READ-BINDING binds
legal_queue_read exactly to legal_operations:queue:read; authorization remains
conjunctive across principal, membership, business role, and granting role,
with no deputy identity inference or financial authority.
2026-09-23 v1.17.0-L8-3-LEGAL-OPERATIONS-RECEIPT-BINDING binds
legal_receipt_write exactly to legal_operations:receipt:write; authorization
remains conjunctive across principal, membership, business role, and granting
role.
2026-09-23 v1.16.0-L8-1-LEGAL-OPERATIONS-DIRECTORY-BINDING binds
legal_directory_write exactly to legal_operations:directory:write; authorization
remains conjunctive across principal, membership, business role, and granting role.
2026-09-17 v1.15.0-C1E-R1 binds the dedicated legal-advisory
generate/read operations to their own tenant permissions without broader authority.
2026-09-17 v1.14.0-C1C-R1 binds the dedicated legal-services
operation to its own tenant permission without broader authority.
2026-09-16 v1.13.0-C1B-R2 binds the dedicated reasoning operation
to its own tenant permission without provider or model selection authority.
2026-09-15 v1.12.0-L7B-WILSY-AI-LEGAL-TOOL-BINDING binds the
authenticated field-service outcome and return operations to dedicated
permissions without transport or financial authority.
2026-09-15 v1.10.0-L7A-LEGAL-OPERATIONS-IAM-BINDING binds the
Legal Operations operations to the canonical permission namespace.
2026-09-13 v1.9.0-M14-P4-BILLING-INTELLIGENCE-EVIDENCE-READ-BINDING
adds the exact billing-intelligence evidence read operation-to-permission
binding while preserving conjunctive authorization and no new authority.
2026-09-13 v1.8.0-M13-P6D-WILSY-AI-CAPACITY-READ-BINDING binds
the exact own-tenant WILSY AI usage-capacity read operation to its canonical
permission without special-case authorization or new authority.
v1.7.0-M11-R8-R3B-P8-P3D-P4A binds four exact credential-security
operations to four dedicated permissions without changing decision schema.
v1.6.0-M11-R8-R3B-P8-P3B-I2-R3 binds the explicit
tenant_inbound_merchant_configuration_remediate operation to its dedicated
permission; no state parsing or lifecycle execution authority is added.
v1.5.0-M11-R8-R3B-P8-P3A binds eight tenant inbound
merchant-configuration/provider-policy operations to their exact permissions;
authorization remains conjunctive and fail-closed with no automatic owner grant.
v1.4.0-M11-R8-R3B-P6A binds the provider-neutral
inbound_collection_authorization_create operation to its exact tenant
privilege; no typed authorization or durable evidence is created here.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2; ISO 27001.
SECURITY / PRIVACY POSTURE: Exact scope, active-state, canonical permission, and fail-closed checks; no JWT/header trust.
TENANT BOUNDARY: Requires exact principal and tenant membership; WILSY AI
capacity and billing-intelligence evidence reads remain own-tenant scoped and
cross-tenant requests deny.
AUTHORITY BOUNDARY: Does not mutate repositories, parse requests, or expose transport errors.
FINANCIAL AUTHORITY BOUNDARY: Financial execution always denies; WILSY AI
capacity and billing-intelligence evidence reads are non-financial; Kennel EOS
remains exclusive.
"""
from __future__ import annotations

from datetime import datetime, timezone
from dataclasses import dataclass
from enum import StrEnum
from types import MappingProxyType
from typing import Protocol, cast
from typing import Any
from tools.eos.auth.principal_status import PrincipalStatus
from tools.eos.auth.tenant_membership import TenantMembershipStatus
from tools.eos.auth.role_assignment import RoleAssignmentStatus
from tools.eos.auth.principal_authority_repository import PrincipalAuthorityNotFoundError, PrincipalAuthorityRepositoryError
from tools.eos.auth.tenant_membership_repository import TenantMembershipNotFoundError, TenantMembershipRepositoryError
from tools.eos.auth.role_assignment_repository import RoleAssignmentNotFoundError, RoleAssignmentRepositoryError
from tools.eos.auth.tenant_business_role_authority import BusinessRoleResolution, resolve_current_tenant_business_role
from tools.eos.auth.tenant_authority_policy import ELIGIBLE, TENANT_ROLES, tenant_role_operation_eligibility, requires_system_authority, SystemAuthorityClassification
from tools.eos.auth.workspace_bootstrap_projection import WILSY_COMPANY_TENANT_ID

from tools.eos.auth.workforce_admission_policy import (
    WorkforceAdmissionDisposition,
    WorkforceAdmissionPolicyError,
    evaluate_workforce_admission,
)
from tools.eos.auth.workforce_authorization_currentness import (
    WorkforceAuthorizationCurrentnessError,
    derive_tenant_principal_workforce_currentness,
)
from tools.eos.workforce.registry.workforce_relationship_registry import (
    WorkforceRelationshipRegistryError,
    list_principal_relationships,
)
from tools.eos.auth.permission_namespace import PermissionDisposition, permission_metadata
from tools.eos.auth.roles import get_roles_granting_permission

VERSION = "v1.77.0-HR-PRACTICE-RECOVERY-BINDING"
class TenantAuthorizationReason(StrEnum):
    AUTHORIZED="AUTHORIZED"; INVALID_INPUT="INVALID_INPUT"; PRINCIPAL_NOT_FOUND="PRINCIPAL_NOT_FOUND"; PRINCIPAL_INACTIVE="PRINCIPAL_INACTIVE"; PRINCIPAL_AUTHORITY_UNAVAILABLE="PRINCIPAL_AUTHORITY_UNAVAILABLE"; MEMBERSHIP_NOT_FOUND="MEMBERSHIP_NOT_FOUND"; MEMBERSHIP_INACTIVE="MEMBERSHIP_INACTIVE"; MEMBERSHIP_AUTHORITY_UNAVAILABLE="MEMBERSHIP_AUTHORITY_UNAVAILABLE"; NO_ACTIVE_TENANT_BUSINESS_ROLE="NO_ACTIVE_TENANT_BUSINESS_ROLE"; NO_ELIGIBLE_TENANT_BUSINESS_ROLE="NO_ELIGIBLE_TENANT_BUSINESS_ROLE"; MULTIPLE_ACTIVE_TENANT_BUSINESS_ROLES="MULTIPLE_ACTIVE_TENANT_BUSINESS_ROLES"; TENANT_BUSINESS_ROLE_AUTHORITY_UNAVAILABLE="TENANT_BUSINESS_ROLE_AUTHORITY_UNAVAILABLE"; PERMISSION_UNKNOWN="PERMISSION_UNKNOWN"; PERMISSION_NOT_CANONICAL="PERMISSION_NOT_CANONICAL"; PERMISSION_NAMESPACE_MISMATCH="PERMISSION_NAMESPACE_MISMATCH"; PERMISSION_OPERATION_MISMATCH="PERMISSION_OPERATION_MISMATCH"; PERMISSION_NOT_GRANTED="PERMISSION_NOT_GRANTED"; ROLE_ASSIGNMENT_INACTIVE="ROLE_ASSIGNMENT_INACTIVE"; BUSINESS_ROLE_INELIGIBLE="BUSINESS_ROLE_INELIGIBLE"; SYSTEM_AUTHORITY_REQUIRED="SYSTEM_AUTHORITY_REQUIRED"; FINANCIAL_EXECUTION_PROHIBITED="FINANCIAL_EXECUTION_PROHIBITED"; ROLE_ASSIGNMENT_AUTHORITY_UNAVAILABLE="ROLE_ASSIGNMENT_AUTHORITY_UNAVAILABLE"; WORKFORCE_NOT_CURRENT="WORKFORCE_NOT_CURRENT"; WORKFORCE_AUTHORITY_UNAVAILABLE="WORKFORCE_AUTHORITY_UNAVAILABLE"
@dataclass(frozen=True, slots=True)
class TenantAuthorizationDecision:
    authorized: bool
    reason: TenantAuthorizationReason
    business_role: str | None = None
    authorization_role: str | None = None
class PrincipalReader(Protocol):
    def resolve(self, principal_id: str, *, session: Any = None) -> object: ...
class MembershipReader(Protocol):
    def resolve(self, principal_id: str, tenant_id: str, *, session: Any = None) -> object: ...
class AssignmentReader(Protocol):
    def resolve(self, principal_id: str, tenant_id: str, role_id: str, *, session: Any = None) -> object: ...
_PLATFORM_EMPLOYER_PERMISSION_PREFIX = "platform_employer:"

_BINDINGS = MappingProxyType({"profile_read":"tenant:profile:read","profile_update":"tenant:profile:write","lifecycle_archive":"tenant:lifecycle:archive","membership_read":"tenant:membership:read","membership_invite":"tenant:membership:write","membership_deactivate":"tenant:membership:write","role_assignment_read":"tenant:role_assignment:read","role_grant":"tenant:role_assignment:write","role_revoke":"tenant:role_assignment:write","audit_read":"audit:read","plan_read":"plan:read","plan_create":"plan:manage","plan_update":"plan:manage","plan_archive":"plan:manage","subscription_read":"subscription:read","subscription_audit_read":"subscription:read","subscription_metrics_read":"subscription:read","subscription_create":"subscription:manage","subscription_update":"subscription:manage","subscription_archive":"subscription:manage","subscription_pause":"subscription:manage","subscription_resume":"subscription:manage","subscription_cancel":"subscription:manage","subscription_upgrade":"subscription:manage","subscription_downgrade":"subscription:manage","subscription_reactivate":"subscription:manage","platform_billing_release":"platform_billing:release","platform_billing_provider_policy_create":"platform_billing:provider_policy:admin","platform_billing_provider_policy_revise":"platform_billing:provider_policy:admin","platform_billing_provider_policy_activate":"platform_billing:provider_policy:admin","platform_billing_provider_policy_revoke":"platform_billing:provider_policy:admin","inbound_collection_authorization_create":"inbound_collection:authorization:create","tenant_inbound_merchant_configuration_register":"inbound_merchant_configuration:register","tenant_inbound_merchant_configuration_lifecycle_transition":"inbound_merchant_configuration:lifecycle","tenant_inbound_merchant_configuration_compromise":"inbound_merchant_configuration:security","tenant_inbound_merchant_configuration_remediate":"inbound_merchant_configuration:remediate","tenant_inbound_provider_policy_create":"inbound_provider_policy:author","tenant_inbound_provider_policy_revise":"inbound_provider_policy:author","tenant_inbound_provider_policy_activate":"inbound_provider_policy:activate","tenant_inbound_provider_policy_deactivate":"inbound_provider_policy:deactivate","tenant_inbound_provider_policy_emergency_disable":"inbound_provider_policy:emergency_disable","tenant_inbound_provider_credential_security_eligibility_issue":"inbound_provider_credential_security:eligibility_issue","tenant_inbound_provider_credential_security_revoke":"inbound_provider_credential_security:revoke","tenant_inbound_provider_credential_security_compromise":"inbound_provider_credential_security:compromise","tenant_inbound_provider_credential_security_rotate":"inbound_provider_credential_security:rotate","wilsy_ai_usage_capacity_read":"wilsy_ai:usage_capacity:read","billing_intelligence_evidence_read":"billing_intelligence:evidence:read","billing_dunning_projection_read":"billing_dunning:projection:read","billing_dunning_projection_evaluate":"billing_dunning:projection:evaluate","legal_instruction_read":"legal_operations:instruction:read","legal_instruction_write":"legal_operations:instruction:write","legal_directory_write":"legal_operations:directory:write","legal_receipt_write":"legal_operations:receipt:write","legal_queue_read":"legal_operations:queue:read","legal_deputy_queue_read":"legal_operations:deputy_queue:read","legal_client_visibility_write":"legal_operations:client_visibility:write","legal_client_matter_read":"legal_operations:client_matter:read","legal_conflict_review_write":"legal_operations:conflict_review:write","legal_client_acceptance_write":"legal_operations:client_acceptance:write","legal_matter_acceptance_instrument_write":"legal_operations:matter_acceptance_instrument:write","legal_matter_acceptance_instrument_approval_write":"legal_operations:matter_acceptance_instrument_approval:write","legal_allocation_read":"legal_operations:allocation:read","legal_allocation_write":"legal_operations:allocation:write","legal_attempt_read":"legal_operations:attempt:read","legal_attempt_write":"legal_operations:attempt:write","legal_attempt_outcome_write":"legal_operations:attempt_outcome:write","legal_return_read":"legal_operations:return:read","legal_return_write":"legal_operations:return:write","legal_billing_read":"legal_operations:billing:read","legal_invoice_read":"legal_operations:invoice:read", 'legal_matter_workflow_transition': 'legal_operations:matter_workflow:transition'})
_BINDINGS = MappingProxyType({**_BINDINGS, "wilsy_ai_legal_tool_read": "wilsy_ai:legal_tool:read", "wilsy_ai_reasoning_execute": "wilsy_ai:reasoning:execute", "wilsy_ai_legal_services_execute": "wilsy_ai:legal_services:execute", "wilsy_ai_legal_advisory_generate": "wilsy_ai:legal_advisory:generate", "wilsy_ai_legal_advisory_read": "wilsy_ai:legal_advisory:read"})
_BINDINGS = MappingProxyType({**_BINDINGS, "legal_matter_mandate_acknowledgment_write": "legal_operations:matter_mandate_acknowledgment:write"})
_BINDINGS = MappingProxyType({**_BINDINGS, "legal_matter_engagement_firm_decision_write": "legal_operations:matter_engagement_firm_decision:write"})
_BINDINGS = MappingProxyType({**_BINDINGS, "legal_matter_representation_firm_decision_write": "legal_operations:matter_representation_firm_decision:write"})
_BINDINGS = MappingProxyType({**_BINDINGS, "tenant_branding_read": "tenant_branding:read", "tenant_branding_profile_manage": "tenant_branding:profile:manage", "tenant_branding_asset_manage": "tenant_branding:asset:manage", "telemetry_event_write": "telemetry:event:write"})
_BINDINGS = MappingProxyType({**_BINDINGS, "legal_evidence_write": "legal_operations:evidence:write"})
_BINDINGS = MappingProxyType({**_BINDINGS, "legal_evidence_cleanup_authorize": "legal_operations:evidence_cleanup:authorize"})
_BINDINGS = MappingProxyType({**_BINDINGS, "legal_notification_recipient_binding_write": "legal_operations:notification_recipient_binding:write"})
_BINDINGS = MappingProxyType({**_BINDINGS, "legal_notification_contact_verification_write": "legal_operations:notification_contact_verification:write"})
_BINDINGS = MappingProxyType({**_BINDINGS, "legal_operating_model_manage": "legal_operations:operating_model:manage"})

_BINDINGS = MappingProxyType({
    "crm_lead_create": "crm:lead:create",
    "crm_lead_read": "crm:lead:read",
    "crm_work_item_read": "crm:work_item:read",
    "crm_work_item_create": "crm:work_item:create",
    "crm_work_item_update": "crm:work_item:update",
    "crm_work_item_complete": "crm:work_item:complete",
    "crm_work_item_reassign": "crm:work_item:reassign",
    "operations_work_item_read": "operations:work_item:read",
    "operations_work_item_create": "operations:work_item:create",
    "operations_work_item_complete": "operations:work_item:complete",
    "operations_work_item_assign": "operations:work_item:assign",
    "operations_work_item_reassign": "operations:work_item:reassign",
    "operations_work_item_revoke": "operations:work_item:revoke",
    "intelligence_work_item_read": "intelligence:work_item:read",
    "intelligence_work_item_create": "intelligence:work_item:create",
    "intelligence_work_item_complete": "intelligence:work_item:complete",
    "intelligence_work_item_assign": "intelligence:work_item:assign",
    "intelligence_work_item_reassign": "intelligence:work_item:reassign",
    "intelligence_work_item_revoke": "intelligence:work_item:revoke",
    "crm_email_template_create": "crm:email_template:create",
    "crm_email_template_read": "crm:email_template:read",
    "crm_email_template_revise": "crm:email_template:revise",
    "crm_email_template_archive": "crm:email_template:archive",
    "crm_email_template_copy": "crm:email_template:copy",
    "crm_email_template_share": "crm:email_template:share",
    **_BINDINGS,
    "hr_employee_relation_write": "hr:employee_relation:write",
    "hr_employee_directory_read": "hr:employee_directory:read",
    "hr_workforce_overview_read": "hr:workforce_overview:read",
    "hr_headcount_requisition_read": "hr:headcount_requisition:read",
    "hr_headcount_requisition_create": "hr:headcount_requisition:create",
    "hr_headcount_requisition_decide": "hr:headcount_requisition:decide",
    "hr_organization_read": "hr:organization:read",
    "hr_organization_create": "hr:organization:create",
    "hr_organization_decide": "hr:organization:decide",
})


_BINDINGS = MappingProxyType({
    **_BINDINGS,
    "hr_document_standard_employment_write":
        "hr:document:standard_employment:write",
    "hr_document_standard_employment_read":
        "hr:document:standard_employment:read",
    "hr_document_employee_relations_restricted_write":
        "hr:document:employee_relations_restricted:write",
    "hr_document_employee_relations_restricted_read":
        "hr:document:employee_relations_restricted:read",
    "hr_document_performance_restricted_write":
        "hr:document:performance_restricted:write",
    "hr_document_performance_restricted_read":
        "hr:document:performance_restricted:read",
    "hr_document_highly_sensitive_health_write":
        "hr:document:highly_sensitive_health:write",
    "hr_document_highly_sensitive_health_read":
        "hr:document:highly_sensitive_health:read",
    "hr_document_highly_sensitive_identity_write":
        "hr:document:highly_sensitive_identity:write",
    "hr_document_highly_sensitive_identity_read":
        "hr:document:highly_sensitive_identity:read",
    "hr_document_separation_restricted_write":
        "hr:document:separation_restricted:write",
    "hr_document_separation_restricted_read":
        "hr:document:separation_restricted:read",
    "hr_document_general_write":
        "hr:document:general:write",
    "hr_document_general_read":
        "hr:document:general:read",
})

_BINDINGS = MappingProxyType({
    **_BINDINGS,
    "tenant_product_entitlement_issue":
        "tenant_product_entitlement:issue",
})

_BINDINGS = MappingProxyType({
    **_BINDINGS,
    "legal_matter_deadline_read":
        "legal_operations:matter_deadline:read",
    "legal_matter_deadline_write":
        "legal_operations:matter_deadline:write",
})

_BINDINGS = MappingProxyType({
    **_BINDINGS,
    "legal_productive_work_read":
        "legal_operations:productive_work:read",
})

_BINDINGS = MappingProxyType({
    **_BINDINGS,
    "legal_work_item_complete":
        "legal_operations:work_item:complete",
})


# P47-R9 — exact Partner provisioning operation/permission binding.
_BINDINGS = MappingProxyType({
    **_BINDINGS,
    "legal_practitioner_matter_binding_provision": "legal_operations:practitioner_matter_binding:provision",
})


# R59: exact reassignment operation-permission binding.
# No workflow mutation, recipient admission or matter clearance.
_BINDINGS = MappingProxyType({
    **_BINDINGS,
    "legal_work_item_reassign": "legal_operations:work_item:reassign",
})


# Projects use one read capability for list/detail and distinct mutation pairs.
# This binding grants no role possession, capacity eligibility, entitlement,
# tenant selection, route admission, or command execution authority.
_BINDINGS = MappingProxyType({
    **_BINDINGS,
    "project_list": "project:read",
    "project_detail": "project:read",
    "project_create": "project:create",
    "project_update": "project:update",
    "project_archive": "project:archive",
    "project_participant_detail": "project:participant:read",
    "project_participant_contribute": "project:participant:contribute",
})

def authorize_tenant_operation(*, principal_id: object, tenant_id: object, permission_id: object, operation: object, principal_repository: Any, membership_repository: Any, role_assignment_repository: Any, business_role_repository: Any, session: Any = None, workforce_relationship_collection: Any = None, selected_business_role: object = None) -> TenantAuthorizationDecision:
    """Compose current truth; ELIGIBLE is only one conjunct and never authorization alone."""
    if not all(isinstance(v, str) and v and v == v.strip() for v in (principal_id, tenant_id, permission_id, operation)):
        return TenantAuthorizationDecision(False, TenantAuthorizationReason.INVALID_INPUT)
    pid, tid, perm, op = cast(str, principal_id), cast(str, tenant_id), cast(str, permission_id), cast(str, operation)
    if (
        perm.startswith((_PLATFORM_EMPLOYER_PERMISSION_PREFIX, "company_operating_document:"))
        and tid != WILSY_COMPANY_TENANT_ID
    ):
        return TenantAuthorizationDecision(
            False,
            TenantAuthorizationReason.PERMISSION_NAMESPACE_MISMATCH,
        )
    try: principal = principal_repository.resolve(pid) if session is None else principal_repository.resolve(pid, session=session)
    except PrincipalAuthorityNotFoundError: return TenantAuthorizationDecision(False, TenantAuthorizationReason.PRINCIPAL_NOT_FOUND)
    except PrincipalAuthorityRepositoryError: return TenantAuthorizationDecision(False, TenantAuthorizationReason.PRINCIPAL_AUTHORITY_UNAVAILABLE)
    if getattr(principal, "status", None) is not PrincipalStatus.ACTIVE: return TenantAuthorizationDecision(False, TenantAuthorizationReason.PRINCIPAL_INACTIVE)
    try: membership = membership_repository.resolve(pid, tid) if session is None else membership_repository.resolve(pid, tid, session=session)
    except TenantMembershipNotFoundError: return TenantAuthorizationDecision(False, TenantAuthorizationReason.MEMBERSHIP_NOT_FOUND)
    except TenantMembershipRepositoryError: return TenantAuthorizationDecision(False, TenantAuthorizationReason.MEMBERSHIP_AUTHORITY_UNAVAILABLE)
    if getattr(membership, "status", None) is not TenantMembershipStatus.ACTIVE: return TenantAuthorizationDecision(False, TenantAuthorizationReason.MEMBERSHIP_INACTIVE)
    if op == "financial_execution": return TenantAuthorizationDecision(False, TenantAuthorizationReason.FINANCIAL_EXECUTION_PROHIBITED)
    system = requires_system_authority(op)
    if system is SystemAuthorityClassification.SYSTEM_REQUIRED: return TenantAuthorizationDecision(False, TenantAuthorizationReason.SYSTEM_AUTHORITY_REQUIRED)
    if system is SystemAuthorityClassification.UNKNOWN: return TenantAuthorizationDecision(False, TenantAuthorizationReason.INVALID_INPUT)
    try: metadata = permission_metadata(perm)
    except ValueError: return TenantAuthorizationDecision(False, TenantAuthorizationReason.PERMISSION_UNKNOWN)
    if metadata.disposition is not PermissionDisposition.CANONICAL: return TenantAuthorizationDecision(False, TenantAuthorizationReason.PERMISSION_NOT_CANONICAL)
    if metadata.namespace != "TENANT" or not metadata.tenant_membership_required or metadata.cross_tenant_capable or metadata.financial_execution_capable: return TenantAuthorizationDecision(False, TenantAuthorizationReason.PERMISSION_NAMESPACE_MISMATCH)
    if _BINDINGS.get(op) != perm: return TenantAuthorizationDecision(False, TenantAuthorizationReason.PERMISSION_OPERATION_MISMATCH)
    if selected_business_role is not None and (not isinstance(selected_business_role, str) or selected_business_role not in TENANT_ROLES or selected_business_role != selected_business_role.strip()): return TenantAuthorizationDecision(False, TenantAuthorizationReason.INVALID_INPUT)
    role_result = resolve_current_tenant_business_role(principal_id=pid, tenant_id=tid, repository=business_role_repository, session=session, operation=op, selected_business_role=selected_business_role)
    if role_result.resolution is not BusinessRoleResolution.RESOLVED:
        if role_result.resolution is BusinessRoleResolution.NO_ELIGIBLE_TENANT_BUSINESS_ROLE:
            return TenantAuthorizationDecision(False, TenantAuthorizationReason.BUSINESS_ROLE_INELIGIBLE, role_result.evidence_role or role_result.role)
        return TenantAuthorizationDecision(False, TenantAuthorizationReason(role_result.resolution.value)) if role_result.resolution.value in TenantAuthorizationReason._value2member_map_ else TenantAuthorizationDecision(False, TenantAuthorizationReason.TENANT_BUSINESS_ROLE_AUTHORITY_UNAVAILABLE)
    if tenant_role_operation_eligibility(role_result.role, op) != ELIGIBLE: return TenantAuthorizationDecision(False, TenantAuthorizationReason.BUSINESS_ROLE_INELIGIBLE, role_result.role)
    if metadata.workforce_currentness_required:
        marker = None
        if session is not None:
            try:
                marker = getattr(
                    session,
                    "in_transaction",
                )
            except Exception:
                marker = None

        active_transaction = (
            marker()
            if callable(marker)
            else marker
        )

        if (
            active_transaction is not True
            or workforce_relationship_collection
            is None
        ):
            return TenantAuthorizationDecision(
                False,
                TenantAuthorizationReason.WORKFORCE_AUTHORITY_UNAVAILABLE,
                role_result.role,
            )

        try:
            relationships = list_principal_relationships(
                "TENANT",
                tid,
                pid,
                collection=workforce_relationship_collection,
                session=session,
            )

            currentness = (
                derive_tenant_principal_workforce_currentness(
                    relationships,
                    tenant_id=tid,
                    principal_id=pid,
                    observed_at=datetime.now(
                        timezone.utc
                    ),
                )
            )

            admission = evaluate_workforce_admission(
                metadata,
                currentness,
            )
        except (
            WorkforceRelationshipRegistryError,
            WorkforceAuthorizationCurrentnessError,
            WorkforceAdmissionPolicyError,
        ):
            return TenantAuthorizationDecision(
                False,
                TenantAuthorizationReason.WORKFORCE_AUTHORITY_UNAVAILABLE,
                role_result.role,
            )
        except Exception:
            return TenantAuthorizationDecision(
                False,
                TenantAuthorizationReason.WORKFORCE_AUTHORITY_UNAVAILABLE,
                role_result.role,
            )

        if (
            admission
            is not WorkforceAdmissionDisposition.SATISFIED
        ):
            return TenantAuthorizationDecision(
                False,
                TenantAuthorizationReason.WORKFORCE_NOT_CURRENT,
                role_result.role,
            )

    inactive_seen = False
    active_role: str | None = None
    for auth_role in get_roles_granting_permission(perm):
        # This role is governed as WILSY-internal. A stale or manually migrated
        # assignment outside the company tenant cannot authorize Projects.
        if auth_role == "PROJECTS_PLATFORM_OWNER" and tid != WILSY_COMPANY_TENANT_ID:
            continue
        try: assignment = role_assignment_repository.resolve(pid, tid, auth_role) if session is None else role_assignment_repository.resolve(pid, tid, auth_role, session=session)
        except RoleAssignmentNotFoundError: continue
        except RoleAssignmentRepositoryError: return TenantAuthorizationDecision(False, TenantAuthorizationReason.ROLE_ASSIGNMENT_AUTHORITY_UNAVAILABLE, role_result.role)
        if getattr(assignment, "status", None) is RoleAssignmentStatus.ACTIVE:
            active_role = auth_role
        else:
            inactive_seen = True
    if active_role is not None:
        return TenantAuthorizationDecision(True, TenantAuthorizationReason.AUTHORIZED, role_result.role, active_role)
    return TenantAuthorizationDecision(False, TenantAuthorizationReason.ROLE_ASSIGNMENT_INACTIVE if inactive_seen else TenantAuthorizationReason.PERMISSION_NOT_GRANTED, role_result.role)

__all__ = ["VERSION", "TenantAuthorizationReason", "TenantAuthorizationDecision", "authorize_tenant_operation"]
# P47-R87: exact Partner issuer operation-permission binding.
_BINDINGS = MappingProxyType({
    **_BINDINGS,
    "legal_practitioner_matter_access_policy_issue": "legal_operations:practitioner_matter_access_policy:issue",
})

# P47-R94: assignment mutation cannot borrow work-item or completion authority.
_BINDINGS = MappingProxyType({
    **_BINDINGS,
    "legal_work_assignment_write": "legal_operations:work_assignment:write",
})

# P47-R95-G30 — exact issuance binding, never assignment/read authority.
_BINDINGS = MappingProxyType({
    **_BINDINGS,
    "legal_work_operational_matter_access_issue": "legal_operations:operational_matter_access:issue",
})

# Commercial agreement operations remain owner-commercial and tenant-scoped.
_BINDINGS = MappingProxyType({
    **_BINDINGS,
    "commercial_agreement_read": "tenant:commercial_agreement:read",
    "commercial_agreement_draft_create": "tenant:commercial_agreement:draft:create",
    "commercial_agreement_execute": "tenant:commercial_agreement:execute",
    "commercial_agreement_activate": "tenant:commercial_agreement:activate",
})



# POS permissions bind to exact own-tenant operations. The POS service still
# revalidates current product entitlement and location assignment per command.
_BINDINGS = MappingProxyType({
    **_BINDINGS,
    "pos_location_assignment_manage": "pos:location_assignment:manage",
    "pos_sale_read": "pos:sale:read",
    "pos_sale_create": "pos:sale:create",
    "pos_tender_create": "pos:tender:create",
    "pos_cash_record": "pos:cash:record",
    "pos_return_create": "pos:return:create",
    "pos_refund_create": "pos:refund:create",
    "pos_movement_authorize": "pos:payment:authorize",
    "pos_inventory_read": "pos:inventory:read",
    "pos_procurement_order_create": "pos:procurement:purchase_order:create",
    "pos_procurement_order_approve": "pos:procurement:purchase_order:approve",
    "pos_goods_receipt_post": "pos:procurement:goods_receipt:post",
    "pos_shift_open": "pos:shift:open",
    "pos_shift_read": "pos:shift:read",
    "pos_shift_close": "pos:shift:close",
})

# Candidate protected-name identity read is a distinct, narrowly scoped permission,\n# never inherited from the general candidate list read.\n# Candidate and offer commands have independent exact tenant IAM bindings.
_BINDINGS = MappingProxyType({**_BINDINGS,
    "hr_hiring_candidate_practice_identity_recover": "hr:hiring_candidate:practice_identity_recover",
    "hr_hiring_candidate_read": "hr:hiring_candidate:read",
    "hr_hiring_candidate_profile_read": "hr:hiring_candidate:profile_read",
    "hr_hiring_candidate_create": "hr:hiring_candidate:create",
    "hr_hiring_candidate_transition": "hr:hiring_candidate:transition",
    "hr_hiring_offer_read": "hr:hiring_offer:read",
    "hr_hiring_offer_create": "hr:hiring_offer:create",
    "hr_hiring_offer_submit": "hr:hiring_offer:submit",
    "hr_hiring_offer_decide": "hr:hiring_offer:decide",
    "hr_hiring_offer_send": "hr:hiring_offer:send",
    "hr_hiring_offer_accept": "hr:hiring_offer:accept",
    "hr_hiring_offer_sign": "hr:hiring_offer:sign",
    "hr_hiring_candidate_evidence_upload": "hr:hiring_candidate_evidence:upload",
    "hr_hiring_candidate_evidence_read": "hr:hiring_candidate_evidence:read",
    "hr_interview_calendar_read": "hr:interview_calendar:read",
    "hr_interview_calendar_manage": "hr:interview_calendar:manage",
})

# Platform-employer operation pairs are exact and remain subject to the
# canonical WILSY tenant fence plus existing current-truth assignment gates.
# Candidate identity acceptance and employee admission are intentionally absent.
_BINDINGS = MappingProxyType({
    **_BINDINGS,
    "platform_employer_employee_directory_read":
        "platform_employer:employee_directory:read",
    "platform_employer_workforce_overview_read":
        "platform_employer:workforce_overview:read",
    "platform_employer_headcount_requisition_read":
        "platform_employer:headcount_requisition:read",
    "platform_employer_headcount_requisition_create":
        "platform_employer:headcount_requisition:create",
    "platform_employer_headcount_requisition_decide":
        "platform_employer:headcount_requisition:decide",
    "platform_employer_candidate_capacity_propose":
        "platform_employer:candidate_capacity:propose",
    "platform_employer_candidate_capacity_decide":
        "platform_employer:candidate_capacity:decide",
    "platform_employer_organization_read":
        "platform_employer:organization:read",
    "platform_employer_organization_create":
        "platform_employer:organization:create",
    "platform_employer_organization_decide":
        "platform_employer:organization:decide",
    "platform_employer_hiring_candidate_read":
        "platform_employer:hiring_candidate:read",
    "platform_employer_interview_calendar_read":
        "platform_employer:interview_calendar:read",
    "platform_employer_interview_calendar_manage":
        "platform_employer:interview_calendar:manage",
    "platform_employer_hiring_candidate_profile_read":
        "platform_employer:hiring_candidate:profile_read",
    "platform_employer_hiring_candidate_create":
        "platform_employer:hiring_candidate:create",
    "platform_employer_hiring_candidate_transition":
        "platform_employer:hiring_candidate:transition",
    "platform_employer_hiring_candidate_evidence_upload":
        "platform_employer:hiring_candidate_evidence:upload",
    "platform_employer_hiring_candidate_evidence_read":
        "platform_employer:hiring_candidate_evidence:read",
    "platform_employer_hiring_offer_read":
        "platform_employer:hiring_offer:read",
    "platform_employer_hiring_offer_create":
        "platform_employer:hiring_offer:create",
    "platform_employer_hiring_offer_submit":
        "platform_employer:hiring_offer:submit",
    "platform_employer_hiring_offer_decide":
        "platform_employer:hiring_offer:decide",
    "platform_employer_hiring_offer_send":
        "platform_employer:hiring_offer:send",
    "platform_employer_hiring_offer_sign":
        "platform_employer:hiring_offer:sign",
    "platform_employer_employee_admission_create":
        "platform_employer:employee_admission:create",
    "platform_employer_corporate_evidence_read":
        "platform_employer:corporate_evidence:read",
    "platform_employer_corporate_evidence_upload":
        "platform_employer:corporate_evidence:upload",
    "platform_employer_corporate_evidence_review":
        "platform_employer:corporate_evidence:review",
})


# Exact company-document pairs still require ACTIVE current assignments,
# canonical company scope and independently eligible business capacity.
_BINDINGS = MappingProxyType({
    **_BINDINGS,
    "company_operating_document_read": "company_operating_document:read",
    "company_operating_document_author": "company_operating_document:author",
    "company_operating_document_publish": "company_operating_document:publish",
})

# HR18 exception operations have dedicated identities; adding an operation map
# is not a grant. Active separately authorized assignments remain required.
_BINDINGS = MappingProxyType({
    **_BINDINGS,
    "hr_hiring_offer_withdraw": "hr:hiring_offer:withdraw",
    "hr_hiring_offer_expire": "hr:hiring_offer:expire",
    "hr_hiring_offer_rescind": "hr:hiring_offer:rescind",
    "platform_employer_hiring_offer_withdraw":
        "platform_employer:hiring_offer:withdraw",
    "platform_employer_hiring_offer_expire":
        "platform_employer:hiring_offer:expire",
    "platform_employer_hiring_offer_rescind":
        "platform_employer:hiring_offer:rescind",
})

# HR19 decision operation is independently permission-bound. It creates no
# principal assignment, candidate transition, offer authority or delegation.
_BINDINGS = MappingProxyType({
    **_BINDINGS,
    "hr_interview_selection_decide": "hr:interview_selection:decide",
    "platform_employer_interview_selection_decide":
        "platform_employer:interview_selection:decide",
})

# ARTIFACT: tools/eos/auth/tenant_authorization.py
# VERSION: v1.78.0-POS-OPERATIONS-BINDINGS
# AUTHORITY BOUNDARY: current-truth composition only; no mutation or transport
# TENANT POSTURE: platform_employer and the internal Projects Platform Owner grant are restricted to the canonical WILSY company tenant; all operations still require exact active membership, eligible business role, exact permission-operation pair, and active granting role
# FAIL-CLOSED POSTURE: unknown, inactive, missing, ambiguous, unavailable, out-of-scope, mismatched, or financial requests deny; admission has no route or command and offer acceptance remains unbound
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS remains exclusive
# END OF WILSY OS SOVEREIGN ARTIFACT
