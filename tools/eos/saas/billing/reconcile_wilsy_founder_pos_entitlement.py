"""TITLE: WILSY Founder POS Entitlement Reconciliation.
VERSION: v1.0.0-FOUNDER-POS-ENTITLEMENT-RECONCILIATION
AUTHORITY: Canonical Founder subscription and tenant entitlement issuance orchestrator.
EPITOME: Dry-run-first reconciliation of the existing Founder POS entitlement; no tenant, principal, role, membership, plan or subscription is created.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/billing/reconcile_wilsy_founder_pos_entitlement.py
COLLABORATION / OWNERSHIP: WILSY OS SaaS entitlement, Founder IAM and POS product billing.
CERTIFICATION / UPDATE DATE: 2026-12-23.
CHANGELOG: v1.0.0-FOUNDER-POS-ENTITLEMENT-RECONCILIATION validates the exact existing WILSY Founder subscription and uses the generic authorized product-entitlement issuance path for POS; dry-run remains the default and --apply is explicit.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Source-verified canonical identity and membership, transaction-bound issuance and no credential output.
TENANT BOUNDARY: Fixed canonical WILSY tenant and principal; no caller-selected identity or tenant.
AUTHORITY BOUNDARY: Existing Founder subscription and active tenant IAM are mandatory; no new principal, role or membership is granted.
FINANCIAL AUTHORITY BOUNDARY: Entitlement issuance only; no payment execution or settlement; Kennel EOS exclusively.
Dry-run is the default; pass --apply to issue only the POS entitlement.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from typing import Any

from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.auth.identity import SovereignIdentity
from tools.eos.auth.principal_authority_repository import PrincipalAuthorityRepository
from tools.eos.auth.principal_status import PrincipalStatus
from tools.eos.auth.role_assignment import RoleAssignmentStatus
from tools.eos.auth.role_assignment_repository import RoleAssignmentRepository
from tools.eos.auth.tenant_business_role import TenantBusinessRoleStatus
from tools.eos.auth.tenant_business_role_repository import TenantBusinessRoleRepository
from tools.eos.auth.tenant_membership import TenantMembershipStatus
from tools.eos.auth.tenant_membership_repository import TenantMembershipRepository
from tools.eos.auth.tenant_authorization_decision_evidence_registry import (
    COLLECTION as AUTHORIZATION_COLLECTION,
    TenantAuthorizationDecisionEvidenceRegistry,
)
from tools.eos.kernel.db import connect_db, disconnect_db, get_client, get_database
from tools.eos.saas.entitlement.product_catalogue import TenantProductId
from tools.eos.saas.entitlement.tenant_product_entitlement_issuance_orchestrator import (
    issue_tenant_product_entitlement,
)
from tools.eos.saas.entitlement.tenant_product_entitlement_registry import (
    CURRENT_COLLECTION,
    HISTORY_COLLECTION,
)

TENANT_ID = "WILSYTENANT-4CD2FZ4O"
PRINCIPAL_ID = "695e423c9d355c0675c6835d"
SUBSCRIPTION_ID = "WILSYSUB-93455E4E"
PLAN_ID = "WILSYPLAN-37B8164F"
BRANDING_FEATURE = "wilsy.vas.tenant_branding.enterprise.v1"
POS_FEATURE = "pos.core"
IDEMPOTENCY_KEY = "founder-pos-internal-entitlement-v1"


class ReconciliationPreflightError(RuntimeError):
    """The exact Founder source or current owner authority is not eligible."""


def _require(condition: bool, code: str) -> None:
    if not condition:
        raise ReconciliationPreflightError(code)


def _identity(database: Any) -> SovereignIdentity:
    """Resolve live Founder principal, membership and owner/admin assignments."""
    principal = PrincipalAuthorityRepository.get(
        PRINCIPAL_ID, database["principal_authorities"]
    )
    membership = TenantMembershipRepository.resolve(
        PRINCIPAL_ID, TENANT_ID, database["tenant_memberships"]
    )
    authorization_role = RoleAssignmentRepository.resolve(
        PRINCIPAL_ID, TENANT_ID, "ENTERPRISE_ADMIN", database["role_assignments"]
    )
    business_role = TenantBusinessRoleRepository.resolve(
        PRINCIPAL_ID, TENANT_ID, database["tenant_business_roles"]
    )
    _require(principal.status is PrincipalStatus.ACTIVE, "PRINCIPAL_NOT_ACTIVE")
    _require(membership.status is TenantMembershipStatus.ACTIVE, "TENANT_MEMBERSHIP_NOT_ACTIVE")
    _require(
        authorization_role.status is RoleAssignmentStatus.ACTIVE,
        "ENTERPRISE_ADMIN_ASSIGNMENT_NOT_ACTIVE",
    )
    _require(
        business_role.status is TenantBusinessRoleStatus.ACTIVE
        and business_role.business_role == "tenant_owner",
        "TENANT_OWNER_BUSINESS_ROLE_NOT_ACTIVE",
    )
    return SovereignIdentity(
        identity_id=PRINCIPAL_ID,
        tenant_id=TENANT_ID,
        username=None,
        email=None,
        roles=[],
        permissions=[],
        auth_method="governed-founder-pos-entitlement-reconciliation",
        status=principal.status,
    )


def _validate_founder_subscription(database: Any) -> None:
    """Validate exact zero-rated Founder source without mutating it."""
    subscriptions = database["subscriptions"]
    plans = database["plans"]
    _require(
        subscriptions.count_documents(
            {"subscription_id": SUBSCRIPTION_ID, "tenant_id": TENANT_ID}
        ) == 1,
        "FOUNDER_SUBSCRIPTION_CARDINALITY_INVALID",
    )
    subscription = subscriptions.find_one(
        {"subscription_id": SUBSCRIPTION_ID, "tenant_id": TENANT_ID}
    )
    plan = plans.find_one({"plan_id": PLAN_ID, "tenant_id": TENANT_ID})
    _require(subscription is not None, "FOUNDER_SUBSCRIPTION_NOT_FOUND")
    _require(plan is not None, "FOUNDER_PLAN_NOT_FOUND")
    assert subscription is not None and plan is not None
    _require(subscription.get("plan_id") == PLAN_ID, "SUBSCRIPTION_PLAN_MISMATCH")
    _require(subscription.get("tier") == "FOUNDER_ENTERPRISE", "SUBSCRIPTION_TIER_MISMATCH")
    _require(subscription.get("status") == "active", "SUBSCRIPTION_NOT_ACTIVE")
    _require(subscription.get("billing_mode") == "PLATFORM", "SUBSCRIPTION_BILLING_MODE_MISMATCH")
    _require(subscription.get("amount") == 0, "SUBSCRIPTION_NOT_ZERO_RATED")
    _require(plan.get("plan_type") == "FOUNDER_ENTERPRISE", "PLAN_TYPE_MISMATCH")
    _require(plan.get("tenant_id") == TENANT_ID, "PLAN_TENANT_MISMATCH")
    _require(plan.get("active") is True, "FOUNDER_PLAN_NOT_ACTIVE")
    _require(plan.get("price") == 0, "FOUNDER_PLAN_NOT_ZERO_RATED")
    plan_features = tuple(plan.get("features") or ())
    subscription_features = tuple(subscription.get("plan_features") or ())
    allowed = {
        (BRANDING_FEATURE,),
        (BRANDING_FEATURE, "legal.core"),
    }
    _require(plan_features in allowed, "FOUNDER_PLAN_FEATURE_SET_UNEXPECTED")
    _require(
        subscription_features in allowed,
        "FOUNDER_SUBSCRIPTION_FEATURE_SNAPSHOT_UNEXPECTED",
    )
    _require(
        subscription_features == plan_features,
        "FOUNDER_PLAN_SUBSCRIPTION_FEATURE_SNAPSHOT_MISMATCH",
    )
    _require(POS_FEATURE not in plan_features, "POS_FEATURE_MUST_USE_INTERNAL_USE_EXCEPTION")


def reconcile(*, apply: bool) -> dict[str, Any]:
    """Inspect exact source and optionally issue POS under current tenant IAM."""
    _require(bool(os.getenv("MONGODB_URI", "").strip()), "MONGODB_URI_UNAVAILABLE")
    connected = False
    try:
        connected_ok, _ = connect_db()
        _require(connected_ok, "MONGODB_CONNECTION_FAILED")
        connected = True
        client = get_client()
        database = get_database()
        _require(client is not None and database is not None, "MONGODB_CONNECTION_UNAVAILABLE")
        _require(database.name == "wilsy", "NON_CANONICAL_DATABASE")
        hello = client.admin.command("hello")
        _require(bool(hello.get("setName")), "MONGO_REPLICA_SET_REQUIRED")
        _require(
            hello.get("isWritablePrimary", hello.get("ismaster")) is True,
            "MONGO_WRITABLE_PRIMARY_REQUIRED",
        )
        _require(
            hello.get("logicalSessionTimeoutMinutes") is not None,
            "MONGO_SESSIONS_REQUIRED",
        )
        identity = _identity(database)
        _validate_founder_subscription(database)

        current = database[CURRENT_COLLECTION].find_one(
            {"tenant_id": TENANT_ID, "product_id": TenantProductId.POS.value}
        )
        if not apply:
            return {
                "outcome": "DRY_RUN",
                "tenant_id": TENANT_ID,
                "principal_id": PRINCIPAL_ID,
                "subscription_id": SUBSCRIPTION_ID,
                "product_id": TenantProductId.POS.value,
                "commercial_feature": POS_FEATURE,
                "existing_lifecycle_state": current.get("lifecycle_state") if current else None,
                "writes_performed": False,
            }

        evidence_registry = TenantAuthorizationDecisionEvidenceRegistry(
            database[AUTHORIZATION_COLLECTION],
            principal_repository=PrincipalAuthorityRepository,
            membership_repository=TenantMembershipRepository,
            role_assignment_repository=RoleAssignmentRepository,
            business_role_repository=TenantBusinessRoleRepository,
        )

        def issue(session: Any):
            return issue_tenant_product_entitlement(
                identity=identity,
                product_id=TenantProductId.POS,
                idempotency_key=IDEMPOTENCY_KEY,
                occurred_at=datetime.now(timezone.utc),
                subscription_collection=database["subscriptions"],
                entitlement_history_collection=database[HISTORY_COLLECTION],
                entitlement_current_collection=database[CURRENT_COLLECTION],
                authorization_evidence_registry=evidence_registry,
                session=session,
            )

        with client.start_session() as session:
            result = session.with_transaction(
                issue,
                read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority", j=True),
                read_preference=ReadPreference.PRIMARY,
            )
        entitlement = result.composition.entitlement
        evidence = result.authorization_evidence
        _require(entitlement.tenant_id == TENANT_ID, "ENTITLEMENT_TENANT_MISMATCH")
        _require(entitlement.product_id is TenantProductId.POS, "ENTITLEMENT_PRODUCT_MISMATCH")
        _require(evidence.tenant_id == TENANT_ID, "AUTHORIZATION_TENANT_MISMATCH")
        _require(evidence.principal_id == PRINCIPAL_ID, "AUTHORIZATION_PRINCIPAL_MISMATCH")
        return {
            "outcome": result.composition.outcome.value,
            "tenant_id": TENANT_ID,
            "principal_id": PRINCIPAL_ID,
            "subscription_id": SUBSCRIPTION_ID,
            "product_id": TenantProductId.POS.value,
            "entitlement_id": entitlement.entitlement_id,
            "lifecycle_state": entitlement.lifecycle_state.value,
            "lifecycle_revision": entitlement.lifecycle_revision,
            "authorization_decision_id": evidence.authorization_decision_id,
            "writes_performed": result.composition.outcome.value != "ACTIVE_REPLAY",
        }
    finally:
        if connected:
            disconnect_db()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--apply",
        action="store_true",
        help="issue the exact Founder POS entitlement after all live authority checks",
    )
    args = parser.parse_args()
    try:
        result = reconcile(apply=args.apply)
    except Exception as error:
        print(json.dumps({
            "outcome": "FAILED_CLOSED",
            "error_type": type(error).__name__,
            "error_code": str(error) if isinstance(error, ReconciliationPreflightError) else "RECONCILIATION_FAILED",
        }, sort_keys=True))
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


# ARTIFACT: reconcile_wilsy_founder_pos_entitlement.py
# VERSION: v1.0.0-FOUNDER-POS-ENTITLEMENT-RECONCILIATION
# AUTHORITY BOUNDARY: Exact Founder POS entitlement issuance only; current tenant IAM and canonical subscription remain mandatory.
# TENANT POSTURE: Fixed canonical WILSY tenant/principal; no caller-selected identity or tenant.
# FAIL-CLOSED POSTURE: Dry-run default; --apply requires live source, role, membership, permission and transaction evidence.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
