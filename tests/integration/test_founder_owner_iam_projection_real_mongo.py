"""Disposable real-Mongo Founder IAM projection reconciliation certification.

TITLE: WILSY Founder Owner IAM Reconciliation Real-Mongo Certification
VERSION: v1.0.0-FOUNDER-IAM-PROJECTION-REAL-MONGO-CERT
AUTHORITY: Synthetic canonical Founder session, isolated loopback replica set.
EPITOME: Certify atomic audited one-shot role restoration without fabricating
ownership ledger, CIPC directorship, or employment state.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_founder_owner_iam_projection_real_mongo.py
COLLABORATION / OWNERSHIP: WILSY EOS security and Issue #300.
CERTIFICATION / UPDATE DATE: 2026-11-30
CHANGELOG: v1.0.0-FOUNDER-IAM-PROJECTION-REAL-MONGO-CERT certifies actual
transactions, replay, same-principal authority and rollback in disposable Mongo.
COMPLIANCE: POPIA section 19; SOC2 CC7.2; ISO 27001.
SECURITY / PRIVACY POSTURE: Synthetic nonhuman credentials and session only.
TENANT BOUNDARY: Isolated database with canonical tenant request identifiers.
AUTHORITY BOUNDARY: Test-only evidence cannot make production Owner ACTIVE.
FINANCIAL AUTHORITY BOUNDARY: None; Kennel EOS exclusively.
"""
from __future__ import annotations

from datetime import datetime, timezone, timedelta
import os
from urllib.parse import urlsplit
from uuid import uuid4

import pytest
from pymongo import MongoClient

from tools.eos.api.tenant_authorization_http import TenantAuthorizationContext
from tools.eos.auth.identity import SovereignIdentity
from tools.eos.auth.principal_status import PrincipalStatus
from tools.eos.auth.tenant_authorization import (
    TenantAuthorizationDecision, TenantAuthorizationReason,
)
from tools.eos.auth.role_assignment_repository import RoleAssignmentRepository
from tools.eos.auth.founder_owner_iam_projection_reconciliation import (
    COMMAND_ID, AUDIT_COLLECTION, RESOLUTION_SHA256,
    RESOLUTION_CERT_SHA256, GOVERNANCE_CERT_SHA256,
    FounderIAMProjectionError, reconcile_founder_iam_projection,
    read_founder_iam_projection,
)
from tools.eos.auth.tenant_ownership_trust_root_registry import SOLO_FOUNDER_TENANT
from tools.eos.auth.tenant_ownership_signed_provider import FOUNDER_PRINCIPAL


class IsolatedCanonicalDatabase:
    """Expose canonical logical database name over a distinct disposable DB."""

    name = "wilsy"

    def __init__(self, physical):
        self._physical = physical
        self.client = physical.client

    def __getitem__(self, collection):
        return self._physical[collection]


@pytest.fixture
def current_founder():
    """Generate only a dedicated loopback replica-set database; never live Atlas."""
    uri = os.environ.get("WILSY_ISSUE_300_REAL_MONGO_URI", "")
    parsed = urlsplit(uri)
    if parsed.hostname not in {"localhost", "127.0.0.1", "::1"} or parsed.port is None:
        pytest.fail("EXPLICIT_DISPOSABLE_LOOPBACK_REPLICA_SET_REQUIRED")
    client = MongoClient(uri, serverSelectionTimeoutMS=3000)
    hello = client.admin.command("hello")
    assert hello.get("setName") == "wilsyVendorCertRS" and hello.get("isWritablePrimary") is True
    physical = client["founder_iam_projection_cert_" + uuid4().hex]
    database = IsolatedCanonicalDatabase(physical)
    principal, tenant = FOUNDER_PRINCIPAL, SOLO_FOUNDER_TENANT
    now = datetime.now(timezone.utc)
    try:
        RoleAssignmentRepository.ensure_indexes(physical.role_assignments)
        physical.principal_authorities.insert_one({
            "principal_id": principal, "status": "ACTIVE", "revision": 0,
        })
        physical.principal_credentials.insert_one({
            "principal_id": principal,
            "normalized_email": "synthetic-founder@example.invalid",
            "password_hash": "$2b$12$" + "a" * 53,
            "credential_revision": 0, "mfa_enabled": True,
        })
        physical.tenant_memberships.insert_one({
            "principal_id": principal, "tenant_id": tenant, "status": "ACTIVE", "revision": 0,
        })
        physical.tenant_business_roles.insert_one({
            "principal_id": principal, "tenant_id": tenant,
            "business_role": "tenant_owner", "status": "ACTIVE",
            "revision": 0, "effective_at": now-timedelta(days=1), "revoked_at": None,
        })
        for role in ("ENTERPRISE_ADMIN", "HR_DIRECTOR", "HR_MANAGER"):
            physical.role_assignments.insert_one({
                "principal_id": principal, "tenant_id": tenant,
                "role_id": role, "status": "ACTIVE", "revision": 0,
            })
        physical.institutional_principal_designations.insert_one({
            "principal_id": principal, "tenant_id": tenant, "designation": "Founder",
            "state": "ACTIVE", "business_role": "tenant_owner",
            "grants_permissions": False,
        })
        physical.tenants.insert_one({
            "tenant_id": tenant, "name": "Synthetic test company",
            "industry": "Technology", "status": "ACTIVE", "created_at": now,
        })
        physical.global_principal_sessions.insert_one({
            "session_reference": "synthetic-current-mfa-session",
            "principal_id": principal, "tenant_id": tenant,
            "business_role": "tenant_owner", "workspace_id": "WILSY_HEADQUARTERS",
            "credential_revision": 0, "membership_revision": 0,
            "capacity_revision": 0, "created_at": now,
            "expires_at": now + timedelta(hours=1),
            "revoked_at": None, "schema_version": 1,
        })
        authenticated = TenantAuthorizationContext(
            SovereignIdentity(
                identity_id=principal, tenant_id=tenant,
                username=None, email=None, auth_method="JWT",
                status=PrincipalStatus.ACTIVE, principal_scope="GLOBAL",
                workspace_id="WILSY_HEADQUARTERS",
                session_reference="synthetic-current-mfa-session",
                membership_revision=0, capacity_revision=0,
            ),
            tenant,
            TenantAuthorizationDecision(
                True, TenantAuthorizationReason.AUTHORIZED,
                "tenant_owner", "ENTERPRISE_ADMIN",
            ),
        )
        yield physical, database, authenticated
    finally:
        client.drop_database(physical.name)
        client.close()


def apply(database, authenticated):
    """Execute one exact synthetic company-approved historical IAM correction."""
    return reconcile_founder_iam_projection(
        database=database, authenticated=authenticated,
        resolution_sha256=RESOLUTION_SHA256,
        certificate_sha256=RESOLUTION_CERT_SHA256,
        governance_certificate_sha256=GOVERNANCE_CERT_SHA256,
    )


def test_atomic_role_audit_readback_replay_and_no_ownership_fabrication(current_founder):
    physical, database, authenticated = current_founder
    assert read_founder_iam_projection(database=database, authenticated=authenticated) is None
    before = physical.role_assignments.count_documents({})
    receipt = apply(database, authenticated)
    assert receipt.role_id == "TENANT_OWNER" and receipt.status == "ACTIVE"
    assert receipt.owner_evidence_admitted is False
    assert receipt.command_reference == COMMAND_ID
    assert physical.role_assignments.count_documents({}) == before + 1
    assert physical[AUDIT_COLLECTION].count_documents({"command_id": COMMAND_ID}) == 1
    assert physical.tenant_ownership_current.count_documents({}) == 0
    assert physical.tenant_ownership_evidence_history.count_documents({}) == 0
    assert apply(database, authenticated) == receipt
    assert physical.role_assignments.count_documents({}) == before + 1
    assert read_founder_iam_projection(database=database, authenticated=authenticated) == receipt


def test_wrong_evidence_and_revoked_session_cannot_grant(current_founder):
    physical, database, authenticated = current_founder
    with pytest.raises(FounderIAMProjectionError, match="DIGEST_MISMATCH"):
        reconcile_founder_iam_projection(
            database=database, authenticated=authenticated,
            resolution_sha256="0"*64, certificate_sha256=RESOLUTION_CERT_SHA256,
            governance_certificate_sha256=GOVERNANCE_CERT_SHA256,
        )
    physical.global_principal_sessions.update_one(
        {"session_reference": "synthetic-current-mfa-session"},
        {"$set": {"revoked_at": datetime.now(timezone.utc)}},
    )
    with pytest.raises(FounderIAMProjectionError, match="CURRENT_MFA_REQUIRED"):
        apply(database, authenticated)
    assert physical.role_assignments.count_documents({"role_id": "TENANT_OWNER"}) == 0
    assert physical[AUDIT_COLLECTION].count_documents({}) == 0


def test_existing_ownership_history_denies_projection_replacement(current_founder):
    physical, database, authenticated = current_founder
    physical.tenant_ownership_evidence_history.insert_one({
        "tenant_id": SOLO_FOUNDER_TENANT, "historical_test": True,
    })
    with pytest.raises(FounderIAMProjectionError, match="EXISTING_OWNERSHIP_LEDGER"):
        apply(database, authenticated)
    assert physical.role_assignments.count_documents({"role_id": "TENANT_OWNER"}) == 0
    assert physical[AUDIT_COLLECTION].count_documents({}) == 0


# ARTIFACT: tests/integration/test_founder_owner_iam_projection_real_mongo.py
# VERSION: v1.0.0-FOUNDER-IAM-PROJECTION-REAL-MONGO-CERT
# AUTHORITY BOUNDARY: Disposable synthetic data, no live privilege issuance.
# TENANT POSTURE: Exact WILSY source constraints in isolated replica set.
# FAIL-CLOSED POSTURE: Tampered digest, revoked MFA and ledger conflict deny.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
