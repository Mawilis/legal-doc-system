"""WILSY OS browser-certificate disposable authority fixture.

TITLE: Authenticated browser certificate fixture
VERSION: v1.21.0-DETERMINISTIC-LEGAL-DOCUMENTS
AUTHORITY: Test-owned disposable Mongo fixture only.
EPITOME: Seed existing EOS repositories with disposable authenticated Legal
         operators, canonical Legal evidence, and a fully correlated current
         tenant-branding chain so Playwright can certify authenticated branding
         HTTP and browser delivery inside one disposable database.
ABSOLUTE CANONICAL PATH:
    /Users/wilsonkhanyezi/legal-doc-system/tests/e2e/browser_cert_fixture.py
COLLABORATION / OWNERSHIP: L8-8M-R3 browser certificate; no production authority.
CERTIFICATION / UPDATE DATE: 2026-12-29
CHANGELOG: v1.21.0-DETERMINISTIC-LEGAL-DOCUMENTS uses fixed synthetic legal-document timestamps so a second seed in the same disposable database replays identical immutable versions instead of conflicting.
CHANGELOG: v1.21.0-DETERMINISTIC-LEGAL-DOCUMENTS splits disposable tenant actor/role, POS, workforce and system-permission seeding into ordered transactions and emits phase/transaction/total seed timing records; branding/legal and matter/incident remain separate.
CHANGELOG: v1.19.0-FOUNDER-DESIGNATION-EVIDENCE-SEED seeds the exact non-IAM Founder title and matching immutable ratification audit expected by the production readback verifier, using only the disposable canonical-tenant actor; no permission is granted.
CHANGELOG: v1.18.0-FOUNDER-TENANT-SESSION-PROJECTION exposes the canonical tenant identifier on the synthetic Founder actor so browser bootstrap can seed non-authoritative session comparison metadata; EOS still revalidates the bearer and tenant.
CHANGELOG: v1.14.0-COMMIT-DISPOSABLE-FOUNDER-AUTHORITY commits the synthetic Founder principal, membership, Owner role and non-granting designation transaction before issuing its disposable session; no live Founder, company, requisition or employee record is used.
CHANGELOG: v1.13.0-DISPOSABLE-CANONICAL-FOUNDER-BROWSER-ACTOR seeds one isolated exact-tenant Founder Owner principal, designation, membership and session for authenticated People Governance navigation; no live Founder, company, requisition or employee record is used.
CHANGELOG: v1.12.1-DISPOSABLE-POS-INVENTORY-OPENING-STOCK-SEAL preserves the synthetic canonical opening RECEIPT movement and on-hand projection inside the fixture-owned Mongo transaction; aligns the repository integrity end seal.
CHANGELOG: v1.12.0-DISPOSABLE-POS-INVENTORY-OPENING-STOCK seeds a canonical opening RECEIPT movement and on-hand projection for the synthetic retail product inside the fixture-owned Mongo transaction, allowing the authenticated sale journey to prove stock decrement against the append-only ledger.
CHANGELOG: v1.8.0-ACTUAL-SEED-EVIDENCE-CONTINUITY separates
           screening-only seed evidence from conflict reviews created by
           subsequent authenticated browser actions. The seed verifier
           and immutable baseline fingerprint require only records
           persisted during seed; the existing full post-browser verify
           still requires the independent human-review record. No record
           is fabricated, seeded retroactively or ignored after creation.
CHANGELOG: v1.7.0-SEEDED-ONLY-SOURCE-READBACK adds a read-only
           verify-seed command for the same-data rollback gate. It verifies
           exact UUID tenant, seeded Legal screening and review, entitlement
           history, workflow transitions, and SYSTEM incident/assignment
           identities before browser-issued response commands exist.
           The existing full verify command is unchanged and remains the
           post-browser response/decision/audit certificate.
CHANGELOG: v1.6.0-SAME-DATABASE-IMMUTABLE-EVIDENCE-FINGERPRINT adds
           a read-only snapshot fingerprint of canonical fixture history,
           event and evidence records from the existing UUID-scoped Mongo
           client. It emits only a digest, never secrets, actors or rows,
           and fails if any required evidence set is empty. Existing
           seed/verify/cleanup commands and authority remain unchanged.
CHANGELOG: v1.2.0 seeds active canonical branding entitlement/profile/selection
           and PNG logo/favicon assets for the authenticated tenant-branding browser
           certificate, and limits seed/verify/cleanup to the runner-owned database.
           v1.3.0 adds a durable Tenant Owner identity and canonical Legal plan/subscription/entitlement for commercial-context browser certification.
           v1.1.1 bounds disposable multi-role passwords below bcrypt's 72-byte
           limit without changing authenticated-session or IAM semantics.
           v1.1.0 adds Partner, Attorney, Paralegal, Secretary and Legal Finance
           authenticated sessions plus one canonical matter for the D6B deadline
           browser certificate; no WILSY AI entitlement or deadline is seeded.
           v1.0.1 adds the canonical ACTIVE D22B5 LEGAL_OPERATIONS product
           entitlement required by the production workspace admission gate.
           v1.0.0 establishes UUID-isolated local-replica-set seeding and
           explicit cleanup. It never targets the configured production URI.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic identities, credentials and image
                            bytes only; no token, credential, or image body is
                            printed, and cleanup is name-bounded to the runner DB.
TENANT BOUNDARY: One authenticated tenant/principal plus one foreign tenant
                 without membership; all rows remain within the runner database.
AUTHORITY BOUNDARY: Fixture setup only. It grants no production authority.
FINANCIAL AUTHORITY BOUNDARY: None; Kennel EOS remains exclusive.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import struct
import time
from datetime import datetime, timezone, timedelta
from pathlib import Path
from uuid import uuid4
from typing import Any
from urllib.parse import parse_qs, urlsplit
import zlib

from bson import json_util
from pymongo import MongoClient
from pymongo.read_concern import ReadConcern
from pymongo.write_concern import WriteConcern

from tools.eos.auth import founder_institutional_designation as founder_designation
from tools.eos.auth.principal_authority import PrincipalAuthority
from tools.eos.auth.principal_authority_repository import (
    PrincipalAuthorityNotFoundError,
    PrincipalAuthorityRepository,
)
from tools.eos.auth.principal_status import PrincipalStatus
from hashlib import sha3_256

from tools.eos.auth.system_permission_assignment import SystemPermissionAssignment
from tools.eos.auth.system_permission_assignment_registry import SystemPermissionAssignmentRegistry
from tools.eos.workforce.domain.workforce_relationship import (
    WorkforceRelationship,
    WorkforceRelationshipStatus,
    WorkforceRelationshipType,
    WorkforceScopeKind,
)
from tools.eos.workforce.registry import workforce_relationship_registry
from tools.eos.system_services.runtime import build_system_services_runtime
from tools.eos.system_services.security_incident import (
    SecurityIncident,
    SecurityIncidentCategory,
    SecurityIncidentEvent,
)
from tools.eos.system_services.security_incident_registry import (
    COLLECTION as SYSTEM_INCIDENT_COLLECTION,
    EVENT_COLLECTION as SYSTEM_INCIDENT_EVENT_COLLECTION,
    SecurityIncidentRegistry,
)
from tools.eos.system_services.security_incident_assignment_registry import (
    COLLECTION as SYSTEM_INCIDENT_ASSIGNMENT_COLLECTION,
    EVENT_COLLECTION as SYSTEM_INCIDENT_ASSIGNMENT_EVENT_COLLECTION,
    SecurityIncidentAssignmentRegistry,
)
from tools.eos.system_services.security_incident_escalation_service import (
    SecurityIncidentEscalationService,
)
from tools.eos.auth.role_assignment import (
    RoleAssignmentAuthority,
    RoleAssignmentStatus,
)
from tools.eos.auth.role_assignment_repository import RoleAssignmentRepository
from tools.eos.auth.tenant_business_role import (
    TenantBusinessRoleAuthority,
    TenantBusinessRoleStatus,
)
from tools.eos.auth.tenant_business_role_repository import TenantBusinessRoleRepository
from tools.eos.auth.tenant_membership import (
    TenantMembershipAuthority,
    TenantMembershipStatus,
)
from tools.eos.auth.tenant_membership_repository import TenantMembershipRepository
from tools.eos.kernel import db as kernel_db
from tools.eos.legal_operations.domain.legal_acceptance import (
    AcceptanceMethod,
    LegalAcceptanceEvidence,
    LegalAgreementType,
    LegalDocumentStatus,
    LegalDocumentVersion,
    canonical_document_digest,
)
from tools.eos.legal_operations.service.legal_acceptance_service import (
    ADMIN_RESPONSIBILITY_BUSINESS_ROLES,
)
from tools.eos.legal_operations.domain.legal_conflict_screening import (
    LegalConflictMatchKind,
    LegalConflictMatchSignal,
    LegalConflictScreeningResult,
    LegalConflictScreeningStatus,
)
from tools.eos.legal_operations.domain.legal_operations_lifecycle import CaseMatter

from tools.eos.legal_operations.domain.legal_operating_catalogue import CATALOGUE_FINGERPRINT
from tools.eos.legal_operations.domain.tenant_legal_operating_model import TenantLegalOperatingModel
from tools.eos.legal_operations.domain.tenant_legal_workflow_activation import TenantLegalWorkflowActivation
from tools.eos.legal_operations.domain.legal_workflow_definition import LegalWorkflowDefinition
from tools.eos.legal_operations.domain.legal_workflow_stage import LegalWorkflowStage
from tools.eos.legal_operations.domain.legal_workflow_topology import LegalWorkflowTopology
from tools.eos.legal_operations.domain.legal_matter_workflow_instance import LegalMatterWorkflowInstance
from tools.eos.legal_operations.domain.legal_work_materialization_policy import (
    LegalOperationalDueRule,
    LegalWorkMaterializationPolicy,
    LegalWorkMaterializationTemplate,
)
from tools.eos.legal_operations.domain.legal_work_assignment import LegalWorkAssignment
from tools.eos.legal_operations.registry.tenant_legal_operating_model_registry import (
    COLLECTION_NAME as LEGAL_OPERATING_MODEL_COLLECTION,
    TenantLegalOperatingModelRegistry,
)
from tools.eos.legal_operations.registry.tenant_legal_workflow_activation_registry import (
    COLLECTION_NAME as LEGAL_WORKFLOW_ACTIVATION_COLLECTION,
    TenantLegalWorkflowActivationRegistry,
)
from tools.eos.legal_operations.registry.legal_workflow_definition_registry import (
    COLLECTION_NAME as LEGAL_WORKFLOW_DEFINITION_COLLECTION,
    LegalWorkflowDefinitionRegistry,
)
from tools.eos.legal_operations.registry.legal_workflow_topology_registry import (
    COLLECTION_NAME as LEGAL_WORKFLOW_TOPOLOGY_COLLECTION,
    LegalWorkflowTopologyRegistry,
)
from tools.eos.legal_operations.registry.legal_workflow_stage_registry import (
    COLLECTION_NAME as LEGAL_WORKFLOW_STAGE_COLLECTION,
    LegalWorkflowStageRegistry,
)
from tools.eos.legal_operations.registry.legal_matter_workflow_instance_registry import (
    COLLECTION_NAME as LEGAL_WORKFLOW_INSTANCE_COLLECTION,
    LegalMatterWorkflowInstanceRegistry,
)
from tools.eos.legal_operations.registry.legal_workflow_gate_satisfaction_registry import (
    COLLECTION_NAME as LEGAL_WORKFLOW_GATE_COLLECTION,
    LegalWorkflowGateSatisfactionRegistry,
)
from tools.eos.legal_operations.registry.legal_matter_workflow_transition_registry import (
    COLLECTION_NAME as LEGAL_WORKFLOW_TRANSITION_COLLECTION,
    LegalMatterWorkflowTransitionRegistry,
)
from tools.eos.legal_operations.registry.legal_work_materialization_policy_registry import (
    COLLECTION_NAME as LEGAL_WORK_MATERIALIZATION_POLICY_COLLECTION,
    LegalWorkMaterializationPolicyRegistry,
)
from tools.eos.legal_operations.registry.legal_work_item_registry import (
    COLLECTION_NAME as LEGAL_WORK_ITEM_COLLECTION,
    LegalWorkItemRegistry,
)
from tools.eos.legal_operations.registry.legal_transition_work_materialization_receipt_registry import (
    COLLECTION_NAME as LEGAL_WORK_MATERIALIZATION_RECEIPT_COLLECTION,
    LegalTransitionWorkMaterializationReceiptRegistry,
)
from tools.eos.legal_operations.registry.legal_work_dependency_edge_registry import (
    COLLECTION_NAME as LEGAL_WORK_DEPENDENCY_COLLECTION,
    LegalWorkDependencyEdgeRegistry,
)
from tools.eos.legal_operations.registry.legal_work_assignment_registry import (
    COLLECTION_NAME as LEGAL_WORK_ASSIGNMENT_COLLECTION,
    LegalWorkAssignmentRegistry,
)
from tools.eos.legal_operations.service.legal_matter_workflow_transition_command_service import (
    LegalMatterWorkflowTransitionCommandService,
)
from tools.eos.legal_operations.service.legal_transition_work_materialization_service import (
    LegalTransitionWorkMaterializationService,
)
from tools.eos.legal_operations.registry.legal_acceptance_registry import (
    LegalAcceptanceRegistry,
)
from tools.eos.legal_operations.registry.legal_document_registry import (
    LegalDocumentRegistry,
)
from tools.eos.legal_operations.registry.legal_conflict_review_registry import (
    LegalConflictReviewRegistry,
)
from tools.eos.legal_operations.registry.legal_conflict_screening_registry import (
    LegalConflictScreeningRegistry,
)
from tools.eos.legal_operations.registry.legal_matter_deadline_registry import (
    LegalMatterDeadlineRegistry,
)
from tools.eos.legal_operations.registry.legal_operations_lifecycle_registry import (
    LegalOperationsLifecycleRegistry,
)
from tools.eos.saas.auth.auth_registry import AuthRegistry
from tools.eos.saas.entitlement import tenant_product_entitlement_registry as entitlement_registry
from tools.eos.saas.domain.tenant_product_entitlement import (
    TenantProductEntitlementState,
    create_tenant_product_entitlement,
)
from tools.eos.saas.entitlement.product_catalogue import TenantProductId
from tools.eos.saas.domain.pos_location_assignment import (
    POSLocationAssignment, POSLocationAssignmentStatus,
)
from tools.eos.saas.billing.pos_location_assignment_registry import (
    POSLocationAssignmentRegistry,
)
from tools.eos.saas.domain.pos_retail_location_profile import POSRetailLocationProfile
from tools.eos.saas.billing.pos_retail_location_profile_registry import (
    POSRetailLocationProfileRegistry,
)
from tools.eos.saas.domain.pos_retail_catalogue import (
    POSProductStatus, POSRetailBarcode, POSRetailPriceSnapshot, POSRetailProduct,
)
from tools.eos.saas.billing.pos_retail_catalogue_registry import POSRetailCatalogueRegistry
from tools.eos.saas.domain.pos_retail_tax import (
    POSRetailTaxRounding, POSRetailTaxSnapshot, POSRetailTaxTreatment,
)
from tools.eos.saas.billing.pos_retail_tax_registry import POSRetailTaxRegistry
from tools.eos.saas.domain.pos_inventory_movement import (
    POSInventoryMovement, POSInventoryMovementType,
)
from tools.eos.saas.billing.pos_inventory_movement_registry import POSInventoryMovementRegistry
from tools.eos.saas.entitlement.tenant_product_entitlement_composer import (
    derive_tenant_product_entitlement_id,
)
from tools.eos.saas.billing.plan_registry import PlanRegistry
from tools.eos.saas.billing.subscription_active_entitlement_composition_service import (
    SubscriptionActiveEntitlementCompositionService,
)
from tools.eos.auth.identity import SovereignIdentity
from tools.eos.saas.tenancy.tenant_registry import TenantRegistry
from tools.eos.saas.billing import tenant_branding_asset_registry as branding_asset_registry
from tools.eos.saas.billing import tenant_branding_entitlement_registry as branding_entitlement_registry
from tools.eos.saas.billing import tenant_branding_profile_registry as branding_profile_registry
from tools.eos.saas.billing.tenant_branding_vas_policy import TenantBrandingTier
from tools.eos.saas.domain.tenant_branding_asset import (
    TenantBrandingAssetKind,
    register_tenant_branding_asset,
)
from tools.eos.saas.domain.tenant_branding_entitlement import (
    TenantBrandingEntitlementState,
    create_tenant_branding_entitlement,
)
from tools.eos.saas.domain.tenant_branding_profile import (
    approve_tenant_branding_profile,
)
from tools.eos.saas.domain.tenant_branding_profile_selection import (
    select_tenant_branding_profile,
)


DEFAULT_URI = "mongodb://127.0.0.1:27027/?replicaSet=wilsyVendorCertRS"
STATE_VERSION = "v1.5.0-INDEPENDENT-RESPONSE-GOVERNANCE"
SYSTEM_WORKFORCE_SCOPE_ID = "browser-cert-platform-workforce"
BROWSER_CERT_DATABASE_PREFIX = "wilsy_l8_8m_r3_"
BRANDING_EVIDENCE_FINGERPRINT = "f" * 128


def _create_and_resolve_fixture_tenant(
    tenant_id: str,
    *,
    name: str,
    alias: str,
    industry: str,
) -> None:
    """Create one synthetic tenant and prove exact canonical readback immediately.

    A rejected create or missing, duplicate, inactive, or unreadable canonical
    row stops fixture seeding before any authentication identity is registered.
    """
    # The browser runner intentionally retains this disposable database across
    # recovery attempts. Reuse one exact tenant row on retry instead of inserting
    # a duplicate canonical identity. Never repair or delete duplicate rows here.
    database = kernel_db.get_database()
    if database is None:
        raise RuntimeError("BROWSER_CERT_KERNEL_DATABASE_UNAVAILABLE")
    tenant_collection = database["tenants"]
    existing_count = tenant_collection.count_documents({"tenant_id": tenant_id})
    if existing_count > 1:
        raise RuntimeError("BROWSER_CERT_FIXTURE_TENANT_EXISTING_DUPLICATE")
    if existing_count == 0:
        result = TenantRegistry.create(
            {
                "tenant_id": tenant_id,
                "name": name,
                "alias": alias,
                "industry": industry,
                "region": "ZA",
                "status": "ACTIVE",
                "verified": True,
            }
        )
        if not isinstance(result, dict) or result.get("success") is not True:
            raise RuntimeError("BROWSER_CERT_FIXTURE_TENANT_CREATE_REJECTED")
    try:
        canonical = TenantRegistry.resolve_canonical_tenant(tenant_id)
    except Exception as exc:
        # Preserve only the bounded registry error token in the child-process
        # certificate. The previous wrapper discarded the underlying cause,
        # making repeated canonical-readback failures impossible to diagnose.
        cause_type = type(exc).__name__
        cause_value = str(exc).strip()
        cause_code = (
            cause_value
            if re.fullmatch(r"[A-Z][A-Z0-9_]{0,95}", cause_value)
            else "UNCLASSIFIED"
        )
        raise RuntimeError(
            "BROWSER_CERT_FIXTURE_TENANT_CANONICAL_READBACK_FAILED:"
            f"{cause_type}:{cause_code}"
        ) from exc
    if (
        getattr(canonical, "tenant_id", None) != tenant_id
        or str(getattr(canonical, "status", "")).upper() != "ACTIVE"
    ):
        raise RuntimeError("BROWSER_CERT_FIXTURE_TENANT_CANONICAL_READBACK_MISMATCH")


def _ensure_fixture_principal_authority(
    principal_id: str,
    collection: Any,
    *,
    session: Any,
) -> None:
    """Create or validate one synthetic principal authority without overwriting it.

    Registration creates only the credential identity. The fixture separately
    admits its principal authority. Replayed seed phases may encounter an
    already-committed authority, which is reusable only when strict readback
    proves the exact principal is ACTIVE at its initial revision.
    """
    try:
        existing = PrincipalAuthorityRepository.get(
            principal_id, collection, session=session,
        )
    except PrincipalAuthorityNotFoundError:
        existing = None
    if existing is not None:
        if (
            existing.principal_id != principal_id
            or existing.status is not PrincipalStatus.ACTIVE
            or existing.revision != 0
        ):
            raise RuntimeError("BROWSER_CERT_FIXTURE_PRINCIPAL_AUTHORITY_READBACK_INVALID")
        return
    # Do not catch DuplicateKeyError here: MongoDB aborts the transaction
    # on duplicate-key command errors. A replay-visible existing record was
    # handled by the read above; a concurrent collision must abort the phase.
    PrincipalAuthorityRepository.create(
        PrincipalAuthority(principal_id, PrincipalStatus.ACTIVE, 0),
        collection,
        session=session,
    )


def _png_pixel(red: int, green: int, blue: int) -> bytes:
    """Build a deterministic valid 1x1 RGBA PNG for disposable image evidence."""
    def chunk(kind: bytes, payload: bytes) -> bytes:
        checksum = zlib.crc32(kind + payload) & 0xFFFFFFFF
        return struct.pack("!I", len(payload)) + kind + payload + struct.pack("!I", checksum)

    header = struct.pack("!2I5B", 1, 1, 8, 6, 0, 0, 0)
    pixel = zlib.compress(bytes((0, red, green, blue, 255)))
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", header)
        + chunk(b"IDAT", pixel)
        + chunk(b"IEND", b"")
    )


def _owned_database(client: MongoClient[Any]) -> Any:
    """Return only the UUID-isolated database created by the browser runner."""
    database = client.get_database()
    if not database.name.startswith(BROWSER_CERT_DATABASE_PREFIX):
        raise RuntimeError("BROWSER_CERT_DATABASE_NOT_OWNED")
    return database


def _uri() -> str:
    value = os.getenv("BROWSER_CERT_MONGO_URI", "").strip()
    parsed = urlsplit(value)
    query = parse_qs(parsed.query)
    if (
        parsed.scheme != "mongodb"
        or parsed.hostname not in {"127.0.0.1", "localhost"}
        or parsed.port is None
        or not 1024 <= parsed.port <= 65535
        or parsed.username is not None
        or parsed.password is not None
        or not (
            query.get("replicaSet") == ["wilsyVendorCertRS"]
            or query.get("directConnection") == ["true"]
        )
    ):
        raise RuntimeError("BROWSER_CERT_LOCAL_REPLICA_SET_URI_REQUIRED")
    return value


def _approved_documents(now: datetime) -> tuple[LegalDocumentVersion, ...]:
    values = (
        (LegalAgreementType.INSTITUTIONAL_CHARTER, "WILSY-OS-INSTITUTIONAL-CHARTER"),
        (LegalAgreementType.USER_TERMS, "WILSY-OS-USER-TERMS"),
        (LegalAgreementType.ACCEPTABLE_USE, "WILSY-OS-ACCEPTABLE-USE"),
        (LegalAgreementType.PRIVACY_NOTICE, "WILSY-OS-PRIVACY-NOTICE"),
        (LegalAgreementType.AI_ASSISTANCE_NOTICE, "WILSY-OS-AI-ASSISTANCE-NOTICE"),
        (
            LegalAgreementType.ADMIN_RESPONSIBILITY_NOTICE,
            "WILSY-OS-ADMIN-RESPONSIBILITY-NOTICE",
        ),
    )
    approved_at = datetime(2026, 1, 1, tzinfo=timezone.utc)
    result: list[LegalDocumentVersion] = []
    for agreement_type, document_id in values:
        reference = f"browser-cert://{document_id.lower()}/1.0.0-approved"
        content = (
            f"Synthetic browser certification document for {agreement_type.value}. "
            "It is not production legal text and grants no authority."
        )
        result.append(
            LegalDocumentVersion(
                document_id=document_id,
                agreement_type=agreement_type,
                version="1.0.0-APPROVED",
                title=f"Synthetic {agreement_type.value}",
                jurisdiction="ZA",
                locale="en-ZA",
                effective_from=approved_at,
                status=LegalDocumentStatus.APPROVED,
                content_reference=reference,
                content=content,
                sha3_512=canonical_document_digest(content, reference),
                created_at=approved_at,
            )
        )
    return tuple(result)


def _screening(tenant_id: str, suffix: str, now: datetime) -> LegalConflictScreeningResult:
    source_party_fingerprint = "a" * 128
    subject_fingerprint = "b" * 128
    matched_fingerprint = "c" * 128
    return LegalConflictScreeningResult(
        tenant_id=tenant_id,
        screening_id=f"browser-screening-{suffix}",
        source_party_id=f"browser-source-party-{suffix}",
        source_case_matter_id=f"browser-matter-{suffix}",
        source_party_fingerprint=source_party_fingerprint,
        subject_identity_fingerprint=subject_fingerprint,
        screened_at=now,
        status=LegalConflictScreeningStatus.REVIEW_REQUIRED,
        matches=(            LegalConflictMatchSignal(
                tenant_id=tenant_id,
                subject_identity_fingerprint=subject_fingerprint,
                source_party_id=f"browser-source-party-{suffix}",
                source_case_matter_id=f"browser-matter-{suffix}",
                source_party_fingerprint=source_party_fingerprint,
                matched_party_id=f"browser-match-party-{suffix}",
                matched_case_matter_id=f"browser-match-matter-{suffix}",
                matched_party_fingerprint=matched_fingerprint,
                match_kind=LegalConflictMatchKind.CROSS_MATTER_EXACT_SUBJECT_MATCH,
            ),
        ),
        source_evidence_reference=f"browser-cert-screening:{suffix}",
        source_evidence_fingerprint=matched_fingerprint,
    )


def _seed_branding_chain(
    *,
    tenant_id: str,
    suffix: str,
    now: datetime,
    session: Any,
    collections: dict[str, Any],
    logo_color: tuple[int, int, int],
) -> dict[str, str]:
    """Persist one canonical current logo/favicon chain in the caller transaction."""
    logo_bytes = _png_pixel(*logo_color)
    favicon_bytes = _png_pixel(245, 158, 11)
    logo_reference = f"asset:{tenant_id}:logo:browser-cert"
    favicon_reference = f"asset:{tenant_id}:favicon:browser-cert"
    pending = create_tenant_branding_entitlement(
        tenant_id=tenant_id,
        entitlement_id=f"branding-entitlement-{suffix}",
        branding_tier=TenantBrandingTier.INSTITUTIONAL,
        source_evidence_reference=f"browser-branding-entitlement:{tenant_id}",
        source_evidence_fingerprint=BRANDING_EVIDENCE_FINGERPRINT,
    )
    logo_asset = register_tenant_branding_asset(
        tenant_id=tenant_id,
        asset_reference=logo_reference,
        asset_kind=TenantBrandingAssetKind.LOGO,
        media_type="image/png",
        content=logo_bytes,
        source_evidence_reference=f"browser-branding-logo:{tenant_id}",
        source_evidence_fingerprint=BRANDING_EVIDENCE_FINGERPRINT,
        registered_at=now,
    )
    favicon_asset = register_tenant_branding_asset(
        tenant_id=tenant_id,
        asset_reference=favicon_reference,
        asset_kind=TenantBrandingAssetKind.FAVICON,
        media_type="image/png",
        content=favicon_bytes,
        source_evidence_reference=f"browser-branding-favicon:{tenant_id}",
        source_evidence_fingerprint=BRANDING_EVIDENCE_FINGERPRINT,
        registered_at=now,
    )
    history = collections["branding_entitlement_history"]
    current = collections["branding_entitlement_current"]
    profiles = collections["branding_profiles"]
    selections = collections["branding_selections"]
    profile_current = collections["branding_profile_current"]
    assets = collections["branding_assets"]

    branding_entitlement_registry.create_or_replay(
        pending, history, current, session=session,
    )
    active = branding_entitlement_registry.transition(
        tenant_id=tenant_id,
        entitlement_id=pending.entitlement_id,
        target_state=TenantBrandingEntitlementState.ACTIVE,
        expected_revision=0,
        evidence_reference=f"browser-branding-activation:{tenant_id}",
        evidence_fingerprint=BRANDING_EVIDENCE_FINGERPRINT,
        occurred_at=now,
        history_collection=history,
        current_collection=current,
        session=session,
    ).entitlement
    branding_asset_registry.create_or_replay(
        logo_asset, logo_bytes, assets, session=session,
    )
    branding_asset_registry.create_or_replay(
        favicon_asset, favicon_bytes, assets, session=session,
    )
    profile = approve_tenant_branding_profile(
        entitlement=active,
        profile_id=f"branding-profile-{suffix}",
        profile_label="Synthetic Browser Certification Brand",
        source_evidence_reference=f"browser-branding-profile:{tenant_id}",
        source_evidence_fingerprint=BRANDING_EVIDENCE_FINGERPRINT,
        approved_at=now,
        approval_evidence_reference=f"browser-branding-approval:{tenant_id}",
        approval_evidence_fingerprint=BRANDING_EVIDENCE_FINGERPRINT,
        logo_asset_reference=logo_reference,
        logo_asset_fingerprint=logo_asset.content_fingerprint,
        primary_color="#2563EB",
        secondary_color="#1E3A8A",
        accent_color="#F59E0B",
        email_display_name="Synthetic Browser Certification Brand",
        favicon_asset_reference=favicon_reference,
        favicon_asset_fingerprint=favicon_asset.content_fingerprint,
    )
    branding_profile_registry.persist_profile(profile, profiles, session=session)
    selection = select_tenant_branding_profile(
        profile=profile,
        current_entitlement=active,
        selection_id=f"branding-selection-{suffix}",
        selection_revision=1,
        selected_at=now,
        selection_evidence_reference=f"browser-branding-selection:{tenant_id}",
        selection_evidence_fingerprint=BRANDING_EVIDENCE_FINGERPRINT,
    )
    branding_profile_registry.persist_selection_and_advance_current(
        selection,
        profiles,
        selections,
        profile_current,
        session=session,
    )
    return {
        "logo_reference": logo_reference,
        "logo_fingerprint": logo_asset.content_fingerprint,
        "favicon_reference": favicon_reference,
        "favicon_fingerprint": favicon_asset.content_fingerprint,
    }



def _seed_canonical_specialist_workflows(
    *,
    client: MongoClient[Any],
    database: Any,
    tenant_id: str,
    actors: dict[str, dict[str, str]],
    now: datetime,
) -> dict[str, dict[str, Any]]:
    """Seed durable workflow → transition → materialization → assignment evidence.

    Every specialist receives two canonical materialized work items. The second
    has a receipt-bound predecessor edge and remains blocked by the deliberately
    unsatisfied stage gate. No browser-only rows or role-derived permissions are
    created.
    """
    operating_models = TenantLegalOperatingModelRegistry(
        database[LEGAL_OPERATING_MODEL_COLLECTION]
    )
    activations = TenantLegalWorkflowActivationRegistry(
        database[LEGAL_WORKFLOW_ACTIVATION_COLLECTION]
    )
    definitions = LegalWorkflowDefinitionRegistry(
        database[LEGAL_WORKFLOW_DEFINITION_COLLECTION]
    )
    topologies = LegalWorkflowTopologyRegistry(
        database[LEGAL_WORKFLOW_TOPOLOGY_COLLECTION],
        definition_registry=definitions,
    )
    stages = LegalWorkflowStageRegistry(
        database[LEGAL_WORKFLOW_STAGE_COLLECTION],
        definition_registry=definitions,
        topology_registry=topologies,
    )
    instances = LegalMatterWorkflowInstanceRegistry(
        database[LEGAL_WORKFLOW_INSTANCE_COLLECTION]
    )
    gates = LegalWorkflowGateSatisfactionRegistry(
        database[LEGAL_WORKFLOW_GATE_COLLECTION],
        instance_registry=instances,
        topology_registry=topologies,
        stage_registry=stages,
    )
    transitions = LegalMatterWorkflowTransitionRegistry(
        database[LEGAL_WORKFLOW_TRANSITION_COLLECTION]
    )
    policies = LegalWorkMaterializationPolicyRegistry(
        database[LEGAL_WORK_MATERIALIZATION_POLICY_COLLECTION]
    )
    work_items = LegalWorkItemRegistry(
        database[LEGAL_WORK_ITEM_COLLECTION]
    )
    receipts = LegalTransitionWorkMaterializationReceiptRegistry(
        database[LEGAL_WORK_MATERIALIZATION_RECEIPT_COLLECTION]
    )
    dependencies = LegalWorkDependencyEdgeRegistry(
        database[LEGAL_WORK_DEPENDENCY_COLLECTION]
    )
    assignments = LegalWorkAssignmentRegistry(
        database[LEGAL_WORK_ASSIGNMENT_COLLECTION]
    )

    for registry_value in (
        operating_models,
        activations,
        definitions,
        topologies,
        stages,
        instances,
        gates,
        transitions,
        policies,
        work_items,
        receipts,
        dependencies,
        assignments,
    ):
        registry_value.ensure_indexes()

    definition = LegalWorkflowDefinition(
        workflow_definition_id="browser-cert-specialist-workflow",
        definition_revision=1,
        owner="PLATFORM",
        owner_tenant_id=None,
        name="Browser Certification Specialist Workflow",
        description_reference="browser-cert-specialist-workflow-description",
        required_operating_item_ids=("PRACTICE_DISPUTES",),
        jurisdiction_references=("ZA",),
        catalogue_fingerprint=CATALOGUE_FINGERPRINT,
    )
    target_stage_ids = {
        key: f"stage-review-{key}"
        for key in ("partner", "attorney", "paralegal", "secretary")
    }
    source = LegalWorkflowStage.from_workflow_definition(
        workflow_definition=definition,
        stage_definition_id="stage-intake",
        name="Matter Intake",
        description_reference="browser-cert-stage-intake",
        is_entry_stage=True,
        is_terminal_stage=False,
        successor_stage_ids=tuple(target_stage_ids.values()),
        work_requirement_references=(),
        completion_gate_references=(),
        automation_references=(),
    )
    target_stages = {
        key: LegalWorkflowStage.from_workflow_definition(
            workflow_definition=definition,
            stage_definition_id=stage_id,
            name=f"{key.title()} Review",
            description_reference=f"browser-cert-stage-review:{key}",
            is_entry_stage=False,
            is_terminal_stage=True,
            successor_stage_ids=(),
            work_requirement_references=(),
            completion_gate_references=("gate:review",),
            automation_references=(),
        )
        for key, stage_id in target_stage_ids.items()
    }
    topology = LegalWorkflowTopology.from_definition_and_stages(
        workflow_definition=definition,
        stages=(source, *target_stages.values()),
    )
    operating_model = TenantLegalOperatingModel(
        tenant_id=tenant_id,
        operating_model_id="browser-cert-specialist-operating-model",
        revision=1,
        activated_item_ids=("PRACTICE_DISPUTES",),
        effective_from=now,
        supersedes_operating_model_id=None,
        catalogue_fingerprint=CATALOGUE_FINGERPRINT,
    )
    activation = TenantLegalWorkflowActivation.from_authorities(
        activation_id="browser-cert-specialist-workflow-activation",
        activation_revision=1,
        operating_model=operating_model,
        workflow_definition=definition,
        workflow_topology=topology,
        commercial_eligibility_evidence_reference="browser-cert-commercial-eligibility",
        activation_reason_reference="browser-cert-specialist-workflow-activation",
        effective_from=now,
    )

    transition_service = LegalMatterWorkflowTransitionCommandService(
        definition_registry=definitions,
        instance_registry=instances,
        topology_registry=topologies,
        stage_registry=stages,
        gate_registry=gates,
        transition_registry=transitions,
    )
    materializer = LegalTransitionWorkMaterializationService(
        transition_registry=transitions,
        workflow_instance_registry=instances,
        policy_registry=policies,
        work_item_registry=work_items,
        receipt_registry=receipts,
        dependency_registry=dependencies,
    )

    def seed_workflow_catalogue(session: Any) -> None:
        operating_models.create_or_replay(operating_model, session=session)
        activations.create_or_replay(activation, session=session)
        definitions.create_or_replay(definition, session=session)
        topologies.create_or_replay(
            topology,
            owner="PLATFORM",
            owner_tenant_id=None,
            session=session,
        )
        stages.create_or_replay(
            source,
            owner="PLATFORM",
            owner_tenant_id=None,
            session=session,
        )
        for target_stage in target_stages.values():
            stages.create_or_replay(
                target_stage,
                owner="PLATFORM",
                owner_tenant_id=None,
                session=session,
            )

    with client.start_session() as session:
        session.with_transaction(seed_workflow_catalogue)

    seeded: dict[str, dict[str, Any]] = {}
    assignment_authority_principal = actors["tenant_owner"]["principal_id"]
    for actor_key, target_stage in target_stages.items():
        actor = actors[actor_key]
        matter_id = f"browser-specialist-matter-{actor_key}-{tenant_id}"
        instance_id = f"browser-specialist-instance-{actor_key}-{tenant_id}"
        transition_id = f"browser-specialist-transition-{actor_key}-{tenant_id}"
        policy_id = f"browser-specialist-policy-{actor_key}-{tenant_id}"
        instance = LegalMatterWorkflowInstance.from_authorities(
            workflow_instance_id=instance_id,
            case_matter_id=matter_id,
            activation=activation,
            workflow_definition=definition,
            workflow_topology=topology,
            started_at=now,
            started_by_principal_id=actor["principal_id"],
            start_authorization_evidence_reference=f"browser-cert-workflow-start:{actor_key}:{tenant_id}",
        )
        first_template_id = f"template-predecessor-{actor_key}"
        second_template_id = f"template-successor-{actor_key}"
        policy = LegalWorkMaterializationPolicy(
            tenant_id=tenant_id,
            policy_id=policy_id,
            policy_revision=1,
            workflow_definition_id=definition.workflow_definition_id,
            workflow_definition_fingerprint=definition.fingerprint,
            target_stage_definition_id=target_stage.stage_definition_id,
            target_stage_fingerprint=target_stage.fingerprint,
            templates=(
                LegalWorkMaterializationTemplate(
                    work_template_id=first_template_id,
                    title=f"{actor_key.title()} predecessor evidence review",
                    due_rule=LegalOperationalDueRule.NONE,
                    due_offset_seconds=None,
                    dependency_template_ids=(),
                    condition_references=(),
                ),
                LegalWorkMaterializationTemplate(
                    work_template_id=second_template_id,
                    title=f"{actor_key.title()} specialist review",
                    due_rule=LegalOperationalDueRule.NONE,
                    due_offset_seconds=None,
                    dependency_template_ids=(first_template_id,),
                    condition_references=(),
                ),
            ),
        )

        def seed_specialist_instance(session: Any) -> dict[str, Any]:
            instances.create_or_replay(instance, session=session)
            transition = transition_service.execute(
                tenant_id=tenant_id,
                transitioned_by_principal_id=actor["principal_id"],
                transition_id=transition_id,
                workflow_instance_id=instance_id,
                target_stage_definition_id=target_stage.stage_definition_id,
                gate_satisfaction_ids=(),
                branch_selection_evidence_reference=(
                    f"browser-cert-specialist-branch-selection:{actor_key}:{tenant_id}"
                ),
                transitioned_at=now + timedelta(minutes=1),
                transition_authorization_evidence_reference=(
                    f"browser-cert-transition-authorization:{actor_key}:{tenant_id}"
                ),
                session=session,
            )
            policies.create_or_replay(policy, session=session)
            materialized = materializer.materialize(
                tenant_id,
                instance_id,
                transition.transition_id,
                session=session,
            )
            if materialized.receipt is None or len(materialized.work_items) != 2:
                raise RuntimeError(
                    f"BROWSER_CERT_SPECIALIST_MATERIALIZATION_INVALID:{actor_key}"
                )
            assignment_ids: list[str] = []
            for work_item in materialized.work_items:
                # Keep the durable assignment identity within the domain's
                # 160-character contract even when a work-item ID is maximal.
                # Actor + full work-item identity remain collision-resistant.
                assignment_id = (
                    f"browser-specialist-{actor_key}-"
                    f"{sha3_256(work_item.work_item_id.encode('utf-8')).hexdigest()}"
                )
                assignments.persist(
                    LegalWorkAssignment(
                        assignment_id=assignment_id,
                        tenant_id=tenant_id,
                        case_matter_id=matter_id,
                        work_item_id=work_item.work_item_id,
                        assignee_principal_id=actor["principal_id"],
                        assigned_by_principal_id=assignment_authority_principal,
                        assigned_at=now + timedelta(minutes=2),
                        assignment_reason_reference=(
                            f"browser-cert-specialist-responsibility:{actor_key}"
                        ),
                        authorization_evidence_reference=(
                            f"browser-cert-specialist-assignment-evidence:{actor_key}"
                        ),
                        supersedes_assignment_id=None,
                    ),
                    session=session,
                )
                assignment_ids.append(assignment_id)
            return {
                "transition": transition,
                "materialized": materialized,
                "assignment_ids": assignment_ids,
            }

        with client.start_session() as session:
            specialist_result = session.with_transaction(seed_specialist_instance)
        transition = specialist_result["transition"]
        materialized = specialist_result["materialized"]
        assignment_ids = specialist_result["assignment_ids"]

        seeded[actor_key] = {
            "principal_id": actor["principal_id"],
            "matter_id": matter_id,
            "workflow_instance_id": instance_id,
            "workflow_definition_id": definition.workflow_definition_id,
            "workflow_topology_fingerprint": topology.fingerprint,
            "stage_definition_id": target_stage.stage_definition_id,
            "transition_id": transition_id,
            "materialization_receipt_id": materialized.receipt.receipt_id,
            "materialization_receipt_fingerprint": materialized.receipt.fingerprint,
            "work_item_ids": [value.work_item_id for value in materialized.work_items],
            "work_item_fingerprints": [value.fingerprint for value in materialized.work_items],
            "assignment_ids": assignment_ids,
            "predecessor_work_item_id": materialized.work_items[0].work_item_id,
            "successor_work_item_id": materialized.work_items[1].work_item_id,
        }

    return seeded


def _seed_independent_module_entitlements(
    *,
    client: MongoClient,
    tenant_id: str,
    now: datetime,
    collections: dict[str, Any],
) -> dict[str, str]:
    """Activate independent module products with synthetic fixture evidence.

    Legal Operations is provisioned by the existing Legal subscription composer.
    Billing, HR, Operations, Intelligence and POS are separate D22B2 product
    entitlements in this disposable browser database. CRM Core is derived from
    the canonical active subscription feature snapshot, not a product flag.
    """
    fingerprint = "d" * 128
    activated: dict[str, str] = {}
    for product_id in (
        TenantProductId.BILLING,
        TenantProductId.HR,
        TenantProductId.OPERATIONS,
        TenantProductId.INTELLIGENCE,
        TenantProductId.POS,
    ):
        entitlement_id = derive_tenant_product_entitlement_id(tenant_id, product_id)
        pending = create_tenant_product_entitlement(
            tenant_id=tenant_id,
            entitlement_id=entitlement_id,
            product_id=product_id,
            source_evidence_reference=f"browser-cert-product-source:{product_id.value}:{tenant_id}",
            source_evidence_fingerprint=fingerprint,
        )

        def activate(session: Any) -> None:
            entitlement_registry.create_or_replay(
                pending,
                collections["entitlement_history"],
                collections["entitlement_current"],
                session=session,
            )
            entitlement_registry.transition(
                tenant_id=tenant_id,
                entitlement_id=entitlement_id,
                target_state=TenantProductEntitlementState.ACTIVE,
                expected_revision=0,                evidence_reference=f"browser-cert-product-activation:{product_id.value}:{tenant_id}",
                evidence_fingerprint=fingerprint,
                occurred_at=now,
                history_collection=collections["entitlement_history"],
                current_collection=collections["entitlement_current"],
                session=session,
            )

        with client.start_session() as session:
            session.with_transaction(activate)
        activated[product_id.value] = entitlement_id
    return activated


def seed(state_path: Path) -> None:
    seed_started_ns = time.monotonic_ns()
    seed_status = "failed"
    seed_run_label = os.environ.get("BROWSER_CERT_SEED_RUN_LABEL", "unspecified")
    print(f"[SEED-STEP] phase=seed_total run={seed_run_label} event=start elapsed_ms=0 writes=unknown", flush=True)
    uri = _uri()
    client = MongoClient(uri, serverSelectionTimeoutMS=5000, tz_aware=True)
    try:
        hello = client.admin.command("hello")
        if hello.get("setName") != "wilsyVendorCertRS" or not hello.get("isWritablePrimary"):
            raise RuntimeError("BROWSER_CERT_MONGO_REPLICA_SET_NOT_WRITABLE")
        database = _owned_database(client)
        connected, _ = kernel_db.connect_db(force_reconnect=True)
        if not connected or kernel_db.get_database() is None:
            raise RuntimeError("BROWSER_CERT_KERNEL_DATABASE_UNAVAILABLE")

        suffix = uuid4().hex
        tenant_id = f"browser-tenant-{suffix}"
        actor_specs = (
            ("tenant_owner", "TENANT_OWNER", "tenant_owner", "Owner"),
            ("location_admin", "TENANT_OWNER", "tenant_owner", "LocationAdmin"),
            ("commercial_admin", "ENTERPRISE_ADMIN", "tenant_owner", "CommercialAdmin"),
            ("partner", "LEGAL_PARTNER", "tenant_legal_partner", "Partner"),
            ("attorney", "LEGAL_ATTORNEY", "tenant_legal_attorney", "Attorney"),
            ("paralegal", "LEGAL_PARALEGAL", "tenant_legal_paralegal", "Paralegal"),
            ("secretary", "LEGAL_SECRETARY", "tenant_legal_secretary", "Secretary"),
            ("finance", "LEGAL_FINANCE", "tenant_legal_finance", "Finance"),
            ("pos_operator", "POS_OPERATOR", "tenant_pos_operator", "POSOperator"),
            ("hr_manager", "HR_MANAGER", "tenant_hr_manager", "HRManager"),
            ("hr_director", "HR_DIRECTOR", "tenant_hr_director", "HRDirector"),
        )
        # BSON stores datetimes at millisecond precision; freeze fixture time
        # to that exact boundary so immutable screening correlation survives
        # the durable write/readback certificate.
        current = datetime.now(timezone.utc)
        now = current.replace(microsecond=(current.microsecond // 1000) * 1000)

        _create_and_resolve_fixture_tenant(
            tenant_id,
            name="Synthetic Browser Certification Tenant",
            alias=f"browser-{suffix}",
            industry="Legal",
        )
        canonical_founder_tenant_id = "WILSYTENANT-4CD2FZ4O"
        _create_and_resolve_fixture_tenant(
            canonical_founder_tenant_id,
            name="Synthetic Canonical Founder Browser Tenant",
            alias=f"browser-founder-{suffix}",
            industry="Technology",
        )
        foreign_tenant_id = f"browser-foreign-{suffix}"
        _create_and_resolve_fixture_tenant(
            foreign_tenant_id,
            name="Synthetic Foreign Branding Tenant",
            alias=f"browser-foreign-{suffix}",
            industry="Legal",
        )
        registry = AuthRegistry()
        actors: dict[str, dict[str, str]] = {}
        system_actors: dict[str, dict[str, str]] = {}
        for key, last_name in (
            ("system_triage", "SystemTriage"),
            ("system_responder", "SystemResponder"),
            ("system_requester", "SystemRequester"),
            ("system_approver", "SystemApprover"),
            ("system_executor", "SystemExecutor"),
        ):
            email = f"browser-{key}-{suffix}@example.com"
            user = registry.register_user(
                email=email,
                password=f"Bcert-{key}-{suffix[:12]}!",
                firstName="Synthetic",
                lastName=last_name,
                role="SYSTEM_SERVICES",
                tenantId=tenant_id,
            )
            database["users"].update_one(
                {"user_id": user.id},
                {"$set": {"mfaRegistered": True}},
            )
            system_actors[key] = {
                "principal_id": user.id,
                "email": email,
                "grant_role": "SYSTEM_SERVICES",
            }
        for key, grant_role, business_role, last_name in actor_specs:
            email = f"browser-{key}-{suffix}@example.com"
            user = registry.register_user(
                email=email,
                password=f"Bcert-{key}-{suffix[:12]}!",
                firstName="Synthetic",
                lastName=last_name,
                role=grant_role,
                tenantId=tenant_id,
            )
            database["users"].update_one(
                {"user_id": user.id},
                {"$set": {"mfaRegistered": True}},
            )
            actors[key] = {
                "principal_id": user.id,
                "email": email,
                "grant_role": grant_role,
                "business_role": business_role,
            }

        founder_email = founder_designation.EMAIL
        founder_user = registry.register_user(
            email=founder_email,
            password=f"Bcert-founder-owner-{suffix[:12]}!",
            firstName="Synthetic",
            lastName="FounderOwner",
            role="TENANT_OWNER",
            tenantId=canonical_founder_tenant_id,
        )
        founder_actor = {
            "principal_id": founder_user.id,
            "email": founder_email,
            "grant_role": "TENANT_OWNER",
            "business_role": "tenant_owner",
            "tenant_id": canonical_founder_tenant_id,
        }

        # A principal is global, not one-per-role. Reject accidental reuse of
        # one credential identity across fixture actors before writing authority.
        principal_owners: dict[str, str] = {}
        for actor_key, actor in (
            [(key, value) for key, value in actors.items()]
            + [(key, value) for key, value in system_actors.items()]
            + [("founder", founder_actor)]
        ):
            principal_id = actor["principal_id"]
            previous_owner = principal_owners.get(principal_id)
            if previous_owner is not None:
                raise RuntimeError(
                    "BROWSER_CERT_FIXTURE_PRINCIPAL_ID_COLLISION:"
                    f"{previous_owner}:{actor_key}"
                )
            principal_owners[principal_id] = actor_key

        collections = {
            "principal": database["principal_authorities"],
            "membership": database["tenant_memberships"],
            "business": database["tenant_business_roles"],
            "roles": database["role_assignments"],
            "documents": database["legal_document_versions"],
            "acceptance": database["legal_acceptance_evidence"],
            "screening": database["legal_conflict_screenings"],
            "review": database["legal_conflict_reviews"],
            "lifecycle": database["legal_operations_lifecycle_evidence"],
            "deadline": database["legal_matter_deadlines"],
            "entitlement_history": database["tenant_product_entitlement_history"],
            "entitlement_current": database["tenant_product_entitlement_current"],
            "pos_location_history": database["pos_location_assignment_history"],
            "pos_location_current": database["pos_location_assignment_current"],
            "pos_retail_profiles": database["pos_retail_location_profiles"],
            "pos_retail_products": database["pos_retail_products"],
            "pos_retail_prices": database["pos_retail_price_snapshots"],
            "pos_retail_taxes": database["pos_retail_tax_snapshots"],
            "pos_inventory_movements": database["pos_inventory_movements"],
            "pos_inventory_positions": database["pos_inventory_positions"],
            "branding_entitlement_history": database[branding_entitlement_registry.HISTORY_COLLECTION],
            "branding_entitlement_current": database[branding_entitlement_registry.CURRENT_COLLECTION],
            "branding_profiles": database[branding_profile_registry.PROFILE_COLLECTION],
            "branding_selections": database[branding_profile_registry.SELECTION_COLLECTION],
            "branding_profile_current": database[branding_profile_registry.CURRENT_COLLECTION],
            "branding_assets": database[branding_asset_registry.COLLECTION],
        }
        permission_assignment_registry = SystemPermissionAssignmentRegistry(
            database["system_permission_assignments"]
        )
        permission_assignment_registry.ensure_indexes()
        workforce_collection = database[workforce_relationship_registry.COLLECTION_NAME]
        workforce_relationship_registry.ensure_indexes(workforce_collection)
        incident_registry = SecurityIncidentRegistry(
            incidents=database[SYSTEM_INCIDENT_COLLECTION],
            events=database[SYSTEM_INCIDENT_EVENT_COLLECTION],
        )
        incident_registry.ensure_indexes()
        incident_assignment_registry = SecurityIncidentAssignmentRegistry(
            assignments=database[SYSTEM_INCIDENT_ASSIGNMENT_COLLECTION],
            events=database[SYSTEM_INCIDENT_ASSIGNMENT_EVENT_COLLECTION],
        )
        incident_assignment_registry.ensure_indexes()
        PrincipalAuthorityRepository.ensure_indexes(collections["principal"])
        TenantMembershipRepository.ensure_indexes(collections["membership"])
        TenantBusinessRoleRepository.ensure_indexes(collections["business"])
        RoleAssignmentRepository.ensure_indexes(collections["roles"])
        LegalDocumentRegistry.ensure_indexes(collections["documents"])
        LegalAcceptanceRegistry.ensure_indexes(collections["acceptance"])
        LegalConflictScreeningRegistry.ensure_indexes(collections["screening"])
        LegalConflictReviewRegistry.ensure_indexes(collections["review"])
        LegalOperationsLifecycleRegistry.ensure_indexes(collections["lifecycle"])
        LegalMatterDeadlineRegistry.ensure_indexes(collections["deadline"])
        entitlement_registry.ensure_indexes(
            collections["entitlement_history"],
            collections["entitlement_current"],
        )
        POSLocationAssignmentRegistry.ensure_indexes(
            collections["pos_location_history"], collections["pos_location_current"],
        )
        POSRetailLocationProfileRegistry.ensure_indexes(
            collections["pos_retail_profiles"],
        )
        POSRetailCatalogueRegistry.ensure_indexes(
            collections["pos_retail_products"], collections["pos_retail_prices"],
        )
        POSRetailTaxRegistry.ensure_indexes(collections["pos_retail_taxes"])
        POSInventoryMovementRegistry.ensure_indexes(
            collections["pos_inventory_movements"], collections["pos_inventory_positions"],
        )
        branding_entitlement_registry.ensure_indexes(
            collections["branding_entitlement_history"],
            collections["branding_entitlement_current"],
        )
        branding_profile_registry.ensure_indexes(
            collections["branding_profiles"],
            collections["branding_selections"],
            collections["branding_profile_current"],
        )
        branding_asset_registry.ensure_indexes(collections["branding_assets"])

        _, system_authorizer = build_system_services_runtime(
            database,
            platform_workforce_scope_id=SYSTEM_WORKFORCE_SCOPE_ID,
        )

        # This synthetic principal is admitted only inside the disposable
        # replica-set database. Its exact tenant designation satisfies the
        # production route's independent Owner/Founder checks without using
        # the real Founder principal, credentials, ownership ledger or data.
        def seed_founder_authority(session: Any) -> None:
            _ensure_fixture_principal_authority(
                founder_actor["principal_id"], collections["principal"], session=session,
            )
            TenantMembershipRepository.insert(
                TenantMembershipAuthority(
                    founder_actor["principal_id"], canonical_founder_tenant_id,
                    TenantMembershipStatus.ACTIVE, 0,
                ),
                collections["membership"], session=session,
            )
            TenantBusinessRoleRepository.insert(
                TenantBusinessRoleAuthority(
                    founder_actor["principal_id"], canonical_founder_tenant_id,
                    "tenant_owner", TenantBusinessRoleStatus.ACTIVE, 0, now, None,
                ),
                collections["business"], session=session,
            )
            for role_id in ("TENANT_OWNER", "ENTERPRISE_ADMIN"):
                RoleAssignmentRepository.insert(
                    RoleAssignmentAuthority(
                        founder_actor["principal_id"], canonical_founder_tenant_id,
                        role_id, RoleAssignmentStatus.ACTIVE, 0,
                    ),
                    collections["roles"], session=session,
                )
            designation_record = {
                "tenant_id": canonical_founder_tenant_id,
                "principal_id": founder_actor["principal_id"],
                "decision": founder_designation.DECISION,
                "designation": "Founder",
                "business_role": founder_designation.BUSINESS_ROLE,
                "state": "ACTIVE",
                "ratified_at": now.isoformat(),
                "authority_basis": "EXPLICIT_FOUNDER_OPERATOR_DIRECTION_20261120",
                "grants_permissions": False,
            }
            designation_proof = founder_designation._digest(designation_record)
            database[founder_designation.COLLECTION].insert_one({
                **designation_record,
                "proof_sha3_512": designation_proof,
            }, session=session)
            database[founder_designation.AUDIT].insert_one({
                "tenant_id": canonical_founder_tenant_id,
                "principal_id": founder_actor["principal_id"],
                "decision": founder_designation.DECISION,
                "proof_sha3_512": designation_proof,
                "event": "FOUNDER_TITLE_RATIFIED",
                "occurred_at": now.isoformat(),
                "grants_permissions": False,
            }, session=session)
        with client.start_session() as session:
            session.with_transaction(
                seed_founder_authority,
                read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority", j=True),
            )
        founder_actor["access_token"] = registry.create_session(founder_user).token

        transaction_durations: dict[str, int] = {}

        def run_seed_phase(phase: str, callback: Any) -> Any:
            started_ns = time.monotonic_ns()
            run_label = os.environ.get("BROWSER_CERT_SEED_RUN_LABEL", "unspecified")
            print(
                f"[SEED-STEP] phase={phase} run={run_label} event=start "
                "elapsed_ms=0 writes=unknown",
                flush=True,
            )
            try:
                result = callback()
            except Exception:
                elapsed_ms = (time.monotonic_ns() - started_ns) // 1_000_000
                print(
                    f"[SEED-STEP] phase={phase} run={run_label} event=abort "
                    f"elapsed_ms={elapsed_ms} writes=unknown",
                    flush=True,
                )
                raise
            elapsed_ms = (time.monotonic_ns() - started_ns) // 1_000_000
            print(
                f"[SEED-STEP] phase={phase} run={run_label} event=end "
                f"elapsed_ms={elapsed_ms} writes=unknown",
                flush=True,
            )
            return result

        def run_seed_transaction(phase: str, callback: Any) -> Any:
            started_ns = time.monotonic_ns()
            run_label = os.environ.get("BROWSER_CERT_SEED_RUN_LABEL", "unspecified")
            print(
                f"[SEED-STEP] phase={phase} run={run_label} transaction=start "
                "elapsed_ms=0 writes=unknown",
                flush=True,
            )
            try:
                with client.start_session() as session:
                    result = session.with_transaction(
                        callback,
                        read_concern=ReadConcern("snapshot"),
                        write_concern=WriteConcern(w="majority", j=True),
                    )
            except Exception:
                elapsed_ms = (time.monotonic_ns() - started_ns) // 1_000_000
                transaction_durations[phase] = elapsed_ms
                print(
                    f"[SEED-STEP] phase={phase} run={run_label} transaction=abort "
                    f"elapsed_ms={elapsed_ms} writes=unknown",
                    flush=True,
                )
                raise
            elapsed_ms = (time.monotonic_ns() - started_ns) // 1_000_000
            transaction_durations[phase] = elapsed_ms
            print(
                f"[SEED-STEP] phase={phase} run={run_label} transaction=end "
                f"elapsed_ms={elapsed_ms} writes=unknown",
                flush=True,
            )
            return result

        def seed_tenant_authority(session: Any) -> None:
            def seed_tenant_actors() -> None:
                for actor in actors.values():
                    principal_id = actor["principal_id"]
                    _ensure_fixture_principal_authority(
                        principal_id, collections["principal"], session=session,
                    )
                    TenantMembershipRepository.insert(
                        TenantMembershipAuthority(
                            principal_id, tenant_id, TenantMembershipStatus.ACTIVE, 0,
                        ),
                        collections["membership"],
                        session=session,
                    )

            def seed_authority_roles() -> None:
                for actor in actors.values():
                    principal_id = actor["principal_id"]
                    TenantBusinessRoleRepository.insert(
                        TenantBusinessRoleAuthority(
                            principal_id, tenant_id, actor["business_role"],
                            TenantBusinessRoleStatus.ACTIVE, 0, now, None,
                        ),
                        collections["business"],
                        session=session,
                    )
                    RoleAssignmentRepository.insert(
                        RoleAssignmentAuthority(
                            principal_id, tenant_id, actor["grant_role"],
                            RoleAssignmentStatus.ACTIVE, 0,
                        ),
                        collections["roles"],
                        session=session,
                    )

            run_seed_phase("tenant_actors", seed_tenant_actors)
            run_seed_phase("authority_roles", seed_authority_roles)

        def seed_tenant_pos(session: Any) -> None:
            POSRetailLocationProfileRegistry.append(
                POSRetailLocationProfile(
                    tenant_id=tenant_id,
                    location_id="browser-cert-store-01",
                    revision=1,
                    currency="ZAR",
                    timezone_name="Africa/Johannesburg",
                    jurisdiction_code="ZA-GP",
                    price_book_id="za-retail",
                    effective_from=now.isoformat(),
                ),
                collections["pos_retail_profiles"],
                session=session,
            )
            synthetic_product = POSRetailProduct(
                tenant_id=tenant_id,
                product_id="synthetic-product-bread-001",
                sku="SYN-BREAD-001",
                name="Synthetic Bread",
                base_unit="EACH",
                tax_category_id="ZA-STANDARD",
                revision=1,
                status=POSProductStatus.ACTIVE,
                barcodes=(POSRetailBarcode("4006381333931"),),
            )
            POSRetailCatalogueRegistry.create_product(
                synthetic_product, collections["pos_retail_products"], session=session,
            )
            POSRetailCatalogueRegistry.append_price_snapshot(
                POSRetailPriceSnapshot(
                    tenant_id=tenant_id,
                    product_id=synthetic_product.product_id,
                    product_revision=1,
                    price_book_id="za-retail",
                    currency="ZAR",
                    unit_price_minor=1250,
                    tax_inclusive=True,
                    effective_from=now.isoformat(),
                ),
                collections["pos_retail_products"], collections["pos_retail_prices"],
                session=session,
            )
            POSRetailTaxRegistry.append(
                POSRetailTaxSnapshot(
                    tenant_id=tenant_id,
                    tax_policy_id="synthetic-za-gp-standard-v1",
                    revision=1,
                    jurisdiction_code="ZA-GP",
                    tax_category_id="ZA-STANDARD",
                    treatment=POSRetailTaxTreatment.TAXABLE,
                    rate_basis_points=1500,
                    tax_inclusive=True,
                    rounding=POSRetailTaxRounding.HALF_UP,
                    effective_from=now.isoformat(),
                ),
                collections["pos_retail_taxes"], session=session,
            )
            POSInventoryMovementRegistry.append(
                POSInventoryMovement(
                    tenant_id=tenant_id,
                    location_id="browser-cert-store-01",
                    movement_id=f"browser-pos-opening-stock-{suffix}",
                    product_id=synthetic_product.product_id,
                    product_revision=1,
                    movement_type=POSInventoryMovementType.RECEIPT,
                    quantity=100,
                    unit="EACH",
                    source_type="SYNTHETIC_FIXTURE_OPENING_STOCK",
                    source_id=f"browser-pos-opening-stock-source-{suffix}",
                    idempotency_key=f"browser-pos-opening-stock:{suffix}",
                    occurred_at=now.isoformat(),
                    recorded_by_principal_id=actors["pos_operator"]["principal_id"],
                ),
                collections["pos_inventory_movements"],
                collections["pos_inventory_positions"],
                session=session,
            )
            for target_key in ("pos_operator", "tenant_owner"):
                pos_assignment = POSLocationAssignment(
                    tenant_id=tenant_id,
                    location_id="browser-cert-store-01",
                    principal_id=actors[target_key]["principal_id"],
                    assignment_id=f"browser-pos-assignment-{target_key}-{suffix}",
                    revision=0,
                    status=POSLocationAssignmentStatus.ACTIVE,
                    authority_reference=f"browser-cert-approved-pos-location:{target_key}:{suffix}",
                    authority_fingerprint="e" * 128,
                    idempotency_key=f"browser-pos-assignment:{target_key}:{suffix}",
                    occurred_at=now,
                    changed_by_principal_id=actors["location_admin"]["principal_id"],
                )
                POSLocationAssignmentRegistry.issue(
                    pos_assignment, collections["pos_location_history"],
                    collections["pos_location_current"], session=session,
                )

        def seed_tenant_workforce(session: Any) -> None:
            for actor_key in ("hr_manager", "hr_director"):
                hr_principal = actors[actor_key]["principal_id"]
                workforce_relationship_registry.persist_revision(
                    WorkforceRelationship(
                        relationship_id=f"browser-hr-worker-{actor_key}-{suffix}",
                        revision=1,
                        scope_kind=WorkforceScopeKind.TENANT,
                        scope_id=tenant_id,
                        principal_id=hr_principal,
                        relationship_type=WorkforceRelationshipType.EMPLOYEE,
                        status=WorkforceRelationshipStatus.ACTIVE,
                        effective_from=now,
                        effective_until=None,
                        status_effective_at=now,
                        reason_reference=f"browser-cert-governed-hr-role:{actor_key}:{suffix}",
                        supersedes_fingerprint=None,
                    ),
                    collection=workforce_collection,
                    session=session,
                )
            for key in (
                "system_triage", "system_responder", "system_requester",
                "system_approver", "system_executor",
            ):
                principal_id = system_actors[key]["principal_id"]
                workforce_relationship_registry.persist_revision(
                    WorkforceRelationship(
                        relationship_id=f"browser-workforce-{key}-{suffix}",
                        revision=1,
                        scope_kind=WorkforceScopeKind.PLATFORM,
                        scope_id=SYSTEM_WORKFORCE_SCOPE_ID,
                        principal_id=principal_id,
                        relationship_type=WorkforceRelationshipType.EMPLOYEE,
                        status=WorkforceRelationshipStatus.ACTIVE,
                        effective_from=now,
                        effective_until=None,
                        status_effective_at=now,
                        reason_reference=f"browser-cert-workforce-approved:{key}:{suffix}",
                        supersedes_fingerprint=None,
                    ),
                    collection=workforce_collection,
                    session=session,
                )

        def seed_tenant_system_permissions(session: Any) -> str:
            for actor in system_actors.values():
                _ensure_fixture_principal_authority(
                    actor["principal_id"], collections["principal"], session=session,
                )
            for key, permission_ids in (
                ("system_triage", ("system_services:queue:read", "system_services:case:triage")),
                ("system_responder", ("system_services:queue:read", "system_services:incident:escalate")),
                ("system_requester", ("system_services:queue:read", "system_services:incident:escalate")),
                ("system_approver", ("system_services:queue:read", "system_services:incident:response:decide")),
                ("system_executor", (
                    "system_services:queue:read",
                    "system_services:incident:response:execute",
                    "system_permission_assignment:revoke",
                )),
            ):
                principal_id = system_actors[key]["principal_id"]
                for permission_id in permission_ids:
                    permission_assignment_registry.create_or_replay(
                        SystemPermissionAssignment.assign(
                            assignment_id=f"browser-system-permission-{key}-{permission_id.replace(':', '-')}-{suffix}",
                            principal_id=principal_id,
                            permission_id=permission_id,
                            assigned_by_principal_id="browser-cert-independent-iam-issuer",
                            assigned_at=now,
                            assignment_evidence_reference=f"browser-cert-approved:{key}:{permission_id}:{suffix}",
                        ),
                        idempotency_key=f"browser-cert:{key}:{permission_id}:{suffix}",
                        session=session,
                    )
            target_permission_assignment_id = f"browser-target-privileged-activation-{suffix}"
            permission_assignment_registry.create_or_replay(
                SystemPermissionAssignment.assign(
                    assignment_id=target_permission_assignment_id,
                    principal_id=actors["partner"]["principal_id"],
                    permission_id="privileged_activation:issue",
                    assigned_by_principal_id="browser-cert-independent-iam-issuer",
                    assigned_at=now,
                    assignment_evidence_reference=f"browser-cert-target-permission:{suffix}",
                ),
                idempotency_key=f"browser-cert-target-permission:{suffix}",
                session=session,
            )
            return target_permission_assignment_id

        def seed_tenant_branding_and_acceptance(session: Any) -> tuple[dict[str, str], dict[str, str]]:
            branding = _seed_branding_chain(
                tenant_id=tenant_id,
                suffix=suffix,
                now=now,
                session=session,
                collections=collections,
                logo_color=(37, 99, 235),
            )
            foreign_branding = _seed_branding_chain(
                tenant_id=foreign_tenant_id,
                suffix=f"foreign-{suffix}",
                now=now,
                session=session,
                collections=collections,
                logo_color=(220, 38, 38),
            )
            documents = _approved_documents(now)
            for document in documents:
                LegalDocumentRegistry.register(
                    document,
                    collections["documents"],
                    session=session,
                )
            acceptance_actors = [(actor, tenant_id) for actor in actors.values()]
            acceptance_actors.append((founder_actor, canonical_founder_tenant_id))
            for actor, acceptance_tenant_id in acceptance_actors:
                principal_id = actor["principal_id"]
                for document in documents:
                    # The server policy requires this sixth document only for
                    # principals whose durable business role carries tenant
                    # administration responsibility. Do not fabricate an
                    # acknowledgement for ordinary Legal practitioners.
                    if (
                        document.agreement_type
                        is LegalAgreementType.ADMIN_RESPONSIBILITY_NOTICE
                        and actor["business_role"]
                        not in ADMIN_RESPONSIBILITY_BUSINESS_ROLES
                    ):
                        continue
                    acceptance_method = (
                        AcceptanceMethod.ACKNOWLEDGEMENT
                        if document.agreement_type is LegalAgreementType.INSTITUTIONAL_CHARTER
                        else AcceptanceMethod.ACCEPTANCE
                    )
                    fingerprint = LegalAcceptanceEvidence.fingerprint_payload(
                        tenant_id=acceptance_tenant_id,
                        principal_id=principal_id,
                        agreement_type=document.agreement_type,
                        document_id=document.document_id,
                        document_version=document.version,
                        document_sha3_512=document.sha3_512,
                        acceptance_method=acceptance_method,
                        locale="en-ZA",
                    )
                    evidence = LegalAcceptanceEvidence(
                        acceptance_id=f"BROWSER-ACCEPT-{uuid4().hex}",
                        tenant_id=acceptance_tenant_id,
                        principal_id=principal_id,
                        agreement_type=document.agreement_type,
                        document_id=document.document_id,
                        document_version=document.version,
                        document_sha3_512=document.sha3_512,
                        accepted_at=now,
                        acceptance_method=acceptance_method,
                        actor_role_at_acceptance=actor["business_role"],
                        session_id=f"browser-cert:{principal_id}",
                        locale="en-ZA",
                        authority_representation="authenticated_user_acknowledgement_only",
                        evidence_fingerprint=fingerprint,
                        idempotency_key=f"browser-cert:{principal_id}:{document.document_id}",
                    )
                    LegalAcceptanceRegistry.create_or_replay(
                        evidence,
                        collections["acceptance"],
                        idempotency_key=evidence.idempotency_key,
                        session=session,
                    )
            return branding, foreign_branding

        def seed_tenant_case_and_incident(session: Any) -> dict[str, Any]:
            matter_id = f"browser-matter-{suffix}"
            LegalOperationsLifecycleRegistry.create(
                CaseMatter(
                    tenant_id=tenant_id,
                    case_matter_id=matter_id,
                    matter_reference=f"BROWSER-MATTER-{suffix[:12]}",
                    opened_at=now,
                    evidence_reference=f"browser-cert-matter:{matter_id}",
                ),
                collections["lifecycle"],
                session=session,
            )
            screening = _screening(tenant_id, suffix, now)
            LegalConflictScreeningRegistry.persist_screening(
                screening,
                collections["screening"],
                session=session,
            )
            # Create a synthetic tenant-reported incident and assign it through
            # the same EOS authorizer/service used by authenticated HTTP routes.
            reporter = actors["partner"]["principal_id"]
            triage_principal = system_actors["system_triage"]["principal_id"]
            responder_principal = system_actors["system_responder"]["principal_id"]
            incident_fingerprint = sha3_256(
                f"browser-incident:{suffix}".encode("utf-8")
            ).hexdigest()
            incident_id = f"browser-incident-{suffix}"
            incident = SecurityIncident(
                incident_id=incident_id,
                tenant_id=tenant_id,
                reporter_principal_id=reporter,
                idempotency_fingerprint=incident_fingerprint,
                category=SecurityIncidentCategory.SUSPECTED_ACCOUNT_COMPROMISE,
                observed_at=now,
                received_at=now,
            )
            incident_event = SecurityIncidentEvent(
                event_id=f"browser-incident-event-{suffix}",
                incident_id=incident_id,
                tenant_id=tenant_id,
                actor_principal_id=reporter,
                event_type="INCIDENT_REPORTED",
                occurred_at=now,
                fingerprint=sha3_256(f"browser-incident-event:{suffix}".encode("utf-8")).hexdigest(),
            )
            incident_registry.create_or_replay(incident, incident_event, session=session)
            incident_registry.record_platform_audit(
                incident=incident, event=incident_event, session=session,
            )
            escalation = SecurityIncidentEscalationService(
                incidents=incident_registry,
                assignments=incident_assignment_registry,
                authorizer=system_authorizer,
                clock=lambda: now,
            )
            seeded_assignment = escalation.assign(
                actor_principal_id=triage_principal,
                assigned_to_principal_id=responder_principal,
                incident_id=incident_id,
                idempotency_key=f"browser-cert-assignment:{suffix}",
                session=session,
            )
            return {
                "incident_id": incident_id,
                "seeded_assignment": seeded_assignment,
                "matter_id": matter_id,
                "screening": screening,
            }

        # T1 preserves tenant principal, membership and role atomicity.
        # T2-T4 isolate POS, workforce and system permissions in fresh sessions.
        run_seed_transaction("tenant_actors+authority_roles", seed_tenant_authority)
        run_seed_transaction("pos", lambda session: run_seed_phase(
            "pos", lambda: seed_tenant_pos(session),
        ))
        run_seed_transaction("workforce", lambda session: run_seed_phase(
            "workforce", lambda: seed_tenant_workforce(session),
        ))
        target_permission_assignment_id = run_seed_transaction(
            "system_permissions",
            lambda session: run_seed_phase(
                "system_permissions",
                lambda: seed_tenant_system_permissions(session),
            ),
        )
        branding, foreign_branding = run_seed_transaction(
            "branding_legal",
            lambda session: run_seed_phase(
                "branding_legal",
                lambda: seed_tenant_branding_and_acceptance(session),
            ),
        )
        seeded_case_and_incident = run_seed_transaction(
            "matter_incident",
            lambda session: run_seed_phase(
                "matter_incident",
                lambda: seed_tenant_case_and_incident(session),
            ),
        )
        incident_id = seeded_case_and_incident["incident_id"]
        seeded_assignment = seeded_case_and_incident["seeded_assignment"]
        matter_id = seeded_case_and_incident["matter_id"]
        screening = seeded_case_and_incident["screening"]

        specialist_workflows = _seed_canonical_specialist_workflows(
            client=client,
            database=database,
            tenant_id=tenant_id,
            actors=actors,
            now=now,
        )

        PlanRegistry.provision_indexes()
        plan = PlanRegistry.create(
            {
                "name": "WILSY Legal Enterprise",
                "price": 14400.0,
                "currency": "ZAR",
                "billingFrequency": "annual",
                "planType": "ENTERPRISE",
                "idempotencyKey": f"browser-cert-plan-{tenant_id}",
                "active": True,
                "features": ["legal.core", "crm.core"],
                "metadata": {"certificate": "WILSY-OWNER-BROWSER-CERT"},
                "tags": ["wilsy-owner-browser-cert"],
                "user": "WILSY-OWNER-BROWSER-CERT",
            }
        )
        if plan.get("success") is not True:
            raise RuntimeError("BROWSER_CERT_LEGAL_PLAN_SEED_FAILED")
        commercial_admin = actors["commercial_admin"]
        commercial_admin_identity = SovereignIdentity(
            identity_id=commercial_admin["principal_id"],
            tenant_id=tenant_id,
            username=commercial_admin["email"],
            email=commercial_admin["email"],
            roles=[],
            permissions=[],
            auth_method="BROWSER_CERT",
            status=PrincipalStatus.ACTIVE,
            session_reference=None,
        )
        commercial = SubscriptionActiveEntitlementCompositionService.create(
            {
                "tenantId": tenant_id,
                "planId": plan["plan"].plan_id,
                "startDate": now.isoformat(),
                "idempotencyKey": f"browser-cert-subscription-{tenant_id}",
                "billingMode": "PLATFORM",
                "onboardingRef": f"BROWSER-CERT-{tenant_id}",
                "metadata": {"certificate": "WILSY-OWNER-BROWSER-CERT"},
            },
            commercial_admin_identity,
        )
        if not commercial.legal_entitlement_applicable or commercial.entitlement_issuance_result is None:
            raise RuntimeError("BROWSER_CERT_LEGAL_COMMERCIAL_SEED_FAILED")

        module_entitlements = _seed_independent_module_entitlements(
            client=client,
            tenant_id=tenant_id,
            now=now,
            collections=collections,
        )
        if TenantProductId.HR.value not in module_entitlements:
            raise RuntimeError("BROWSER_CERT_HR_ENTITLEMENT_MISSING")
        def verify_seed_readback() -> None:
            for role in ("hr_manager", "hr_director"):
                evidence = actors[role]
                if database[workforce_relationship_registry.COLLECTION_NAME].count_documents({
                    "principal_id": evidence["principal_id"],
                    "scope_kind": WorkforceScopeKind.TENANT.value,
                    "scope_id": tenant_id,
                }) != 1:
                    raise RuntimeError("BROWSER_CERT_HR_WORKFORCE_READBACK_MISSING")
            for actor in actors.values():
                if registry.get_user_by_id(actor["principal_id"]) is None:
                    raise RuntimeError("BROWSER_CERT_USER_READBACK_FAILED")
            for actor in system_actors.values():
                if registry.get_user_by_id(actor["principal_id"]) is None:
                    raise RuntimeError("BROWSER_CERT_SYSTEM_USER_READBACK_FAILED")

        run_seed_phase("verification", verify_seed_readback)
        for actor in actors.values():
            user = registry.get_user_by_id(actor["principal_id"])
            if user is None:
                raise RuntimeError("BROWSER_CERT_USER_READBACK_FAILED")
            actor["access_token"] = registry.create_session(user).token
        for actor in system_actors.values():
            user = registry.get_user_by_id(actor["principal_id"])
            if user is None:
                raise RuntimeError("BROWSER_CERT_SYSTEM_USER_READBACK_FAILED")
            actor["access_token"] = registry.create_session(user).token
        partner = actors["partner"]
        state_path.write_text(
            json.dumps(
                {
                    "state_version": STATE_VERSION,
                    "database_name": database.name,
                    "tenant_id": tenant_id,
                    "module_entitlements": module_entitlements,
                    "principal_id": partner["principal_id"],
                    "email": partner["email"],
                    "access_token": partner["access_token"],
                    "actors": {**actors, "founder_owner": founder_actor},
                    "system_actors": system_actors,
                    "system_incident_id": incident_id,
                    "system_assignment_id": seeded_assignment.assignment_id,
                    "system_target_permission_assignment_id": target_permission_assignment_id,
                    "system_workforce_scope_id": SYSTEM_WORKFORCE_SCOPE_ID,
                    "matter_id": matter_id,
                    "screening_id": screening.screening_id,
                    "source_case_matter_id": screening.source_case_matter_id,
                    "foreign_tenant_id": foreign_tenant_id,
                    "branding": branding,
                    "foreign_branding": foreign_branding,
                    "specialist_workflows": specialist_workflows,
                },
                sort_keys=True,
            ),
            encoding="utf-8",
        )
        seed_status = "success"
        run_label = os.environ.get("BROWSER_CERT_SEED_RUN_LABEL", "unspecified")
        summary = ",".join(
            f"{name}:{duration}ms" for name, duration in transaction_durations.items()
        )
        print(
            f"[SEED-STEP] phase=transaction_summary run={run_label} "
            f"elapsed_ms={sum(transaction_durations.values())} writes=unknown "
            f"transactions={summary}",
            flush=True,
        )
    finally:
        client.close()
        total_elapsed_ms = (time.monotonic_ns() - seed_started_ns) // 1_000_000
        print(
            f"[SEED-STEP] phase=seed_total run={seed_run_label} event=end "
            f"status={seed_status} elapsed_ms={total_elapsed_ms} writes=unknown",
            flush=True,
        )


def cleanup() -> None:
    uri = _uri()
    client = MongoClient(uri, serverSelectionTimeoutMS=5000)
    try:
        database = _owned_database(client)
        client.drop_database(database.name)
    finally:
        client.close()


def verify(state_path: Path) -> None:
    uri = _uri()
    state = json.loads(state_path.read_text(encoding="utf-8"))
    client = MongoClient(uri, serverSelectionTimeoutMS=5000)
    try:
        database = _owned_database(client)
        module_entitlements = state.get("module_entitlements")
        expected_module_products = {
            "BILLING", "HR", "OPERATIONS", "INTELLIGENCE", "POS",
        }
        if (
            not isinstance(module_entitlements, dict)
            or set(module_entitlements) != expected_module_products
        ):
            raise RuntimeError("BROWSER_CERT_SIX_MODULE_ENTITLEMENT_STATE_INVALID")
        history = database["tenant_product_entitlement_history"]
        current = database["tenant_product_entitlement_current"]
        legal_entitlement_id = derive_tenant_product_entitlement_id(
            state["tenant_id"], TenantProductId.LEGAL_OPERATIONS,
        )
        expected_entitlements = {
            **module_entitlements,
            TenantProductId.LEGAL_OPERATIONS.value: legal_entitlement_id,
        }
        with client.start_session() as session:
            session.start_transaction(read_concern=ReadConcern("snapshot"))
            for product_key, entitlement_id in expected_entitlements.items():
                entitlement = entitlement_registry.get_current(
                    state["tenant_id"], entitlement_id, history, current, session=session,
                )
                product_id = entitlement.product_id
                product_id_value = (
                    product_id.value
                    if isinstance(product_id, TenantProductId)
                    else product_id
                )
                if (
                    product_id_value != product_key
                    or entitlement.lifecycle_state is not TenantProductEntitlementState.ACTIVE
                    or entitlement.lifecycle_revision != 1
                ):
                    raise RuntimeError(
                        f"BROWSER_CERT_MODULE_ENTITLEMENT_NOT_ACTIVE:{product_key}"
                    )
            session.commit_transaction()
        specialist_workflows = state.get("specialist_workflows")
        if not isinstance(specialist_workflows, dict) or set(specialist_workflows) != {
            "partner", "attorney", "paralegal", "secretary",
        }:
            raise RuntimeError("BROWSER_CERT_SPECIALIST_WORKFLOW_STATE_INVALID")
        for actor_key, evidence in specialist_workflows.items():
            tenant_id = state["tenant_id"]
            actor = state["actors"][actor_key]
            work_ids = evidence["work_item_ids"]
            assignment_ids = evidence["assignment_ids"]
            instance = database[LEGAL_WORKFLOW_INSTANCE_COLLECTION].find_one({
                "tenant_id": tenant_id,
                "workflow_instance_id": evidence["workflow_instance_id"],
            })
            transition = database[LEGAL_WORKFLOW_TRANSITION_COLLECTION].find_one({
                "tenant_id": tenant_id,
                "transition_id": evidence["transition_id"],
                "workflow_instance_id": evidence["workflow_instance_id"],
                "target_stage_definition_id": evidence["stage_definition_id"],
            })
            receipt = database[LEGAL_WORK_MATERIALIZATION_RECEIPT_COLLECTION].find_one({
                "tenant_id": tenant_id,
                "transition_id": evidence["transition_id"],
                "receipt_id": evidence["materialization_receipt_id"],
                "fingerprint": evidence["materialization_receipt_fingerprint"],
            })
            work_rows = list(database[LEGAL_WORK_ITEM_COLLECTION].find({
                "tenant_id": tenant_id,
                "work_item_id": {"$in": work_ids},
            }))
            dependency = database[LEGAL_WORK_DEPENDENCY_COLLECTION].find_one({
                "tenant_id": tenant_id,
                "source_materialization_receipt_id": evidence["materialization_receipt_id"],
                "predecessor_work_item_id": evidence["predecessor_work_item_id"],
                "successor_work_item_id": evidence["successor_work_item_id"],
            })
            assignment_rows = list(database[LEGAL_WORK_ASSIGNMENT_COLLECTION].find({
                "tenant_id": tenant_id,
                "assignment_id": {"$in": assignment_ids},
                "work_item_id": {"$in": work_ids},
                "assignee_principal_id": actor["principal_id"],
            }))
            if (
                instance is None
                or transition is None
                or receipt is None
                or len(work_rows) != 2
                or dependency is None
                or len(assignment_rows) != 2
                or {row["work_item_id"] for row in assignment_rows} != set(work_ids)
                or any(row.get("tenant_id") != tenant_id for row in work_rows)
                or any(row.get("assignee_principal_id") != actor["principal_id"] for row in assignment_rows)
            ):
                raise RuntimeError(
                    f"BROWSER_CERT_SPECIALIST_DURABLE_LINEAGE_INVALID:{actor_key}"
                )

        screening_count = database["legal_conflict_screenings"].count_documents(
            {"tenant_id": state["tenant_id"], "screening_id": state["screening_id"]}
        )
        review_count = database["legal_conflict_reviews"].count_documents(
            {"tenant_id": state["tenant_id"], "screening_id": state["screening_id"]}
        )
        if screening_count != 1 or review_count != 1:
            raise RuntimeError("BROWSER_CERT_DURABLE_REVIEW_CARDINALITY_INVALID")

        system_actors = state["system_actors"]
        system_actor_ids = [system_actors[key]["principal_id"] for key in (
            "system_requester", "system_approver", "system_executor",
        )]
        if len(set(system_actor_ids)) != 3 or set(system_actor_ids) & {
            state["actors"]["partner"]["principal_id"],
        }:
            raise RuntimeError("BROWSER_CERT_RESPONSE_ACTOR_INDEPENDENCE_INVALID")
        required_permissions = {
            "system_requester": "system_services:incident:escalate",
            "system_approver": "system_services:incident:response:decide",
            "system_executor": "system_services:incident:response:execute",
        }
        for actor_key, permission_id in required_permissions.items():
            principal_id = system_actors[actor_key]["principal_id"]
            permission = database["system_permission_assignments"].find_one({
                "principal_id": principal_id,
                "permission_id": permission_id,
                "status": "ACTIVE",
            })
            workforce = database["workforce_relationship_history"].find_one({
                "principal_id": principal_id,
                "scope_kind": "PLATFORM",
                "scope_id": state["system_workforce_scope_id"],
                "status": "ACTIVE",
            })
            if permission is None or workforce is None:
                raise RuntimeError("BROWSER_CERT_RESPONSE_ACTOR_AUTHORITY_EVIDENCE_INVALID")

        response_request_key = "browser-response-request-" + state["database_name"]
        response_decision_id = "response-" + sha3_256(
            (
                state["system_incident_id"]
                + "\\0"
                + state["system_actors"]["system_requester"]["principal_id"]
                + "\\0"
                + response_request_key
            ).encode("utf-8")
        ).hexdigest()
        decisions = database["system_security_incident_response_decisions"]
        rejection_request_key = "browser-response-rejection-request-" + state["database_name"]
        rejection_decision_id = "response-" + sha3_256(
            (
                state["system_incident_id"]
                + "\\0"
                + system_actors["system_requester"]["principal_id"]
                + "\\0"
                + rejection_request_key
            ).encode("utf-8")
        ).hexdigest()
        rejected = decisions.find_one({"decision_id": rejection_decision_id})
        if (
            rejected is None
            or rejected.get("status") != "REJECTED"
            or rejected.get("revision") != 1
            or rejected.get("requested_by_principal_id") != system_actors["system_requester"]["principal_id"]
            or rejected.get("decided_by_principal_id") != system_actors["system_approver"]["principal_id"]
        ):
            raise RuntimeError("BROWSER_CERT_RESPONSE_REJECTION_BINDING_INVALID")
        decision_events = database["system_security_incident_response_decision_events"]
        rejection_event_keys = [
            f"system-services-response-decision:{rejection_decision_id}:revision:0",
            f"system-services-response-decision:{rejection_decision_id}:revision:1",
        ]
        for revision, event_type in (
            (0, "SECURITY_INCIDENT_RESPONSE_REQUESTED"),
            (1, "SECURITY_INCIDENT_RESPONSE_REJECTED"),        ):
            event = decision_events.find_one({"decision_id": rejection_decision_id, "revision": revision})
            if event is None or event.get("event_type") != event_type:
                raise RuntimeError("BROWSER_CERT_RESPONSE_REJECTION_EVENT_CHAIN_INVALID")
        if decision_events.count_documents({"decision_id": rejection_decision_id}) != 2:
            raise RuntimeError("BROWSER_CERT_REJECTED_DECISION_MUST_NOT_EXECUTE")
        audit = database["system_platform_audit_events"]
        outbox = database["system_platform_audit_outbox"]
        if audit.count_documents({"event_key": {"$in": rejection_event_keys}}) != 2:
            raise RuntimeError("BROWSER_CERT_RESPONSE_REJECTION_AUDIT_INVALID")
        if outbox.count_documents({
            "event_key": {"$in": rejection_event_keys},
            "status": "PENDING",
            "attempts": 0,
        }) != 2:
            raise RuntimeError("BROWSER_CERT_RESPONSE_REJECTION_OUTBOX_INVALID")

        decision = decisions.find_one({"decision_id": response_decision_id})
        if (
            decision is None
            or decision.get("status") != "APPROVED"
            or decision.get("revision") != 1
            or decision.get("target_principal_id") != state["actors"]["partner"]["principal_id"]
            or decision.get("target_assignment_id") != state["system_target_permission_assignment_id"]
            or decision.get("target_permission_id") != "privileged_activation:issue"
            or decision.get("requested_by_principal_id") != system_actors["system_requester"]["principal_id"]
            or decision.get("decided_by_principal_id") != system_actors["system_approver"]["principal_id"]
            or decision.get("requested_by_principal_id") == decision.get("decided_by_principal_id")
        ):
            raise RuntimeError("BROWSER_CERT_RESPONSE_DECISION_DURABLE_BINDING_INVALID")

        decision_events = database["system_security_incident_response_decision_events"]
        expected_events = {
            0: "SECURITY_INCIDENT_RESPONSE_REQUESTED",
            1: "SECURITY_INCIDENT_RESPONSE_APPROVED",
            2: "SECURITY_INCIDENT_RESPONSE_EXECUTED",
        }
        for revision, event_type in expected_events.items():
            event = decision_events.find_one(
                {"decision_id": response_decision_id, "revision": revision}
            )
            if event is None or event.get("event_type") != event_type:
                raise RuntimeError("BROWSER_CERT_RESPONSE_EVENT_CHAIN_INVALID")
            if revision == 2 and event.get("actor_principal_id") != system_actors["system_executor"]["principal_id"]:
                raise RuntimeError("BROWSER_CERT_RESPONSE_EXECUTOR_EVIDENCE_INVALID")

        event_keys = [
            f"system-services-response-decision:{response_decision_id}:revision:0",
            f"system-services-response-decision:{response_decision_id}:revision:1",
            f"system-services-response-execution:{response_decision_id}:revision:2",
        ]
        audit = database["system_platform_audit_events"]
        outbox = database["system_platform_audit_outbox"]
        if audit.count_documents({"event_key": {"$in": event_keys}}) != 3:
            raise RuntimeError("BROWSER_CERT_RESPONSE_AUDIT_CARDINALITY_INVALID")
        if outbox.count_documents({
            "event_key": {"$in": event_keys},
            "status": "PENDING",
            "attempts": 0,
        }) != 3:
            raise RuntimeError("BROWSER_CERT_RESPONSE_OUTBOX_NOT_PENDING")

        revoked = database["system_permission_assignments"].find_one({
            "assignment_id": state["system_target_permission_assignment_id"],
            "principal_id": state["actors"]["partner"]["principal_id"],
            "permission_id": "privileged_activation:issue",
            "status": "REVOKED",
            "revoked_by_principal_id": state["system_actors"]["system_executor"]["principal_id"],
        })
        if revoked is None:
            raise RuntimeError("BROWSER_CERT_CANONICAL_PERMISSION_REVOCATION_MISSING")
    finally:
        client.close()


def verify_seed(state_path: Path) -> None:
    """Verify only canonical seed-owned records for source-switch continuity.

    The full browser verifier separately requires response decisions created
    later by Playwright. No response decisions are invented or bypassed here.
    Exact tenant and seeded identifiers are asserted on the same disposable
    replica using one read-only snapshot transaction.
    """
    state = json.loads(state_path.read_text(encoding="utf-8"))
    client = MongoClient(_uri(), serverSelectionTimeoutMS=5000)
    try:
        database = _owned_database(client)
        tenant_id = state.get("tenant_id")
        if (
            state.get("database_name") != database.name
            or not isinstance(tenant_id, str)
            or not tenant_id.startswith("browser-tenant-")
        ):
            raise RuntimeError("BROWSER_CERT_SEED_SCOPE_INVALID")
        with client.start_session() as session:
            session.start_transaction(read_concern=ReadConcern("snapshot"))
            try:
                for name, identifier_key, identifier_field in (
                    ("legal_conflict_screenings", "screening_id", "screening_id"),
                    (SYSTEM_INCIDENT_COLLECTION, "system_incident_id", "incident_id"),
                    (SYSTEM_INCIDENT_ASSIGNMENT_COLLECTION, "system_assignment_id", "assignment_id"),
                ):
                    expected = state.get(identifier_key)
                    if not isinstance(expected, str) or not expected:
                        raise RuntimeError("BROWSER_CERT_SEED_IDENTIFIER_INVALID")
                    selector = {identifier_field: expected}
                    if name == "legal_conflict_screenings":
                        selector["tenant_id"] = tenant_id
                    if database[name].count_documents(selector, session=session) != 1:
                        raise RuntimeError("BROWSER_CERT_SEEDED_SOURCE_RECORD_MISSING")
                if database["tenant_product_entitlement_history"].count_documents(
                    {"tenant_id": tenant_id}, session=session,
                ) < 6:
                    raise RuntimeError("BROWSER_CERT_SEEDED_ENTITLEMENT_HISTORY_MISSING")
                workflows = state.get("specialist_workflows")
                if not isinstance(workflows, dict) or set(workflows) != {
                    "partner", "attorney", "paralegal", "secretary",
                }:
                    raise RuntimeError("BROWSER_CERT_SEEDED_WORKFLOW_SCOPE_INVALID")
                for evidence in workflows.values():
                    if database[LEGAL_WORKFLOW_TRANSITION_COLLECTION].count_documents({
                        "tenant_id": tenant_id,
                        "transition_id": evidence["transition_id"],
                    }, session=session) != 1:
                        raise RuntimeError("BROWSER_CERT_SEEDED_WORKFLOW_TRANSITION_MISSING")
            finally:
                session.abort_transaction()
    finally:
        client.close()


def fingerprint(state_path: Path) -> None:
    """Output a redacted digest of immutable synthetic work/audit evidence.

    Uses this fixture's existing, exact disposable database client/guard.
    It never creates a distinct database consumer or writes records. Source
    event history is checked across the same physical MongoDB lifecycle.
    """
    state = json.loads(state_path.read_text(encoding="utf-8"))
    client = MongoClient(_uri(), serverSelectionTimeoutMS=5000)
    try:
        database = _owned_database(client)
        if (
            state.get("database_name") != database.name
            or not str(state.get("tenant_id", "")).startswith("browser-tenant-")
        ):
            raise RuntimeError("BROWSER_CERT_FINGERPRINT_SCOPE_INVALID")
        # Conflict review is created only by later authenticated browser
        # actions, not the seed. Its absence during this source-only
        # continuity rehearsal is mandatory, not a missing seed record.
        names = (
            "legal_conflict_screenings",
            "tenant_product_entitlement_history",
            LEGAL_WORKFLOW_TRANSITION_COLLECTION,
        )
        digest = sha3_256()
        with client.start_session() as session:
            session.start_transaction(read_concern=ReadConcern("snapshot"))
            try:
                for name in names:
                    rows = list(database[name].find({}, session=session))
                    if not rows:
                        raise RuntimeError("BROWSER_CERT_FINGERPRINT_SOURCE_EMPTY")
                    digest.update(name.encode("utf-8"))
                    for encoded in sorted(
                        json_util.dumps(row, sort_keys=True) for row in rows
                    ):
                        digest.update(encoded.encode("utf-8"))
                session.abort_transaction()
            except Exception:
                session.abort_transaction()
                raise
        print(digest.hexdigest())
    finally:
        client.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Disposable browser-cert fixture")
    parser.add_argument("command", choices=("seed", "verify", "verify-seed", "fingerprint", "cleanup"))
    parser.add_argument("--state", type=Path)
    args = parser.parse_args()
    if args.command == "seed":
        if args.state is None:
            raise SystemExit("--state is required for seed")
        seed(args.state)
    elif args.command == "verify":
        if args.state is None:
            raise SystemExit("--state is required for verify")
        verify(args.state)
    elif args.command == "verify-seed":
        if args.state is None:
            raise SystemExit("--state is required for verify-seed")
        verify_seed(args.state)
    elif args.command == "fingerprint":
        if args.state is None:
            raise SystemExit("--state is required for fingerprint")
        fingerprint(args.state)
    else:
        cleanup()


if __name__ == "__main__":
    main()


# ARTIFACT: browser_cert_fixture.py
# VERSION: v1.21.0-DETERMINISTIC-LEGAL-DOCUMENTS
# AUTHORITY BOUNDARY: disposable synthetic browser-cert fixture only
# TENANT POSTURE: authenticated tenant and unjoined foreign tenant in a runner-owned disposable database
# FAIL-CLOSED POSTURE: wrong URI, unavailable replica set, and seed failures stop
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS remains exclusive
# END OF WILSY OS SOVEREIGN ARTIFACT