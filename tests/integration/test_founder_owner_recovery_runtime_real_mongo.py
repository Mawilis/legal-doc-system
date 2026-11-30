"""TITLE: WILSY Founder Signed Recovery Real-Mongo Certificate
VERSION: v1.0.0
AUTHORITY: Disposable loopback replica-set integration evidence only.
EPITOME: Exercise real signed claims, canonical stored session/currentness,
ownership persistence, IAM insert, readback, rollback and concurrent replay.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_founder_owner_recovery_runtime_real_mongo.py
COLLABORATION / OWNERSHIP: Existing signed-provider certificate fixtures and
canonical EOS repositories; only generated disposable databases are touched.
CERTIFICATION / UPDATE DATE: 2026-11-30
CHANGELOG: v1.0.0 adds full recovery transaction tests including BSON-stable
fingerprint readback and preservation of all existing role/capacity records.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic identity/session/evidence and temporary
keys only. Fixtures never authenticate a human or enroll production roots.
TENANT BOUNDARY: Canonical scope constants inside an isolated generated database.
AUTHORITY BOUNDARY: Real Mongo atomicity/currentness with synthetic source proofs;
this is neither live Atlas recovery nor authenticated Founder/browser evidence.
FINANCIAL AUTHORITY BOUNDARY: None; Kennel EOS exclusively.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
from datetime import datetime, timedelta, timezone
import json
from functools import partial
from types import SimpleNamespace
import os
from pathlib import Path
import runpy
from threading import Barrier, Lock
from urllib.parse import urlsplit
from uuid import uuid4

import pytest
from pymongo import MongoClient

from tools.eos.api.tenant_authorization_http import TenantAuthorizationContext
from tools.eos.auth.founder_owner_recovery_runtime import _RecoveryOnlyAdmission
from tools.eos.auth.founder_owner_recovery_transaction import FounderOwnerRecoveryTransaction, FounderOwnerTransactionError
from tools.eos.auth.identity import SovereignIdentity
from tools.eos.auth.principal_status import PrincipalStatus
from tools.eos.auth.principal_authority_repository import PrincipalAuthorityRepository
from tools.eos.auth.tenant_membership_repository import TenantMembershipRepository
from tools.eos.auth.role_assignment_repository import RoleAssignmentRepository
from tools.eos.auth.tenant_authorization import TenantAuthorizationDecision, TenantAuthorizationReason, authorize_tenant_operation
from tools.eos.auth.tenant_business_role_repository import TenantBusinessRoleRepository
from tools.eos.auth.tenant_ownership_evidence_registry import TenantOwnershipEvidenceRegistry
from tools.eos.auth.tenant_ownership_lifecycle_command import TenantOwnershipLifecycleCommand
from tools.eos.auth import tenant_ownership_signed_provider as signed
from tools.eos.auth.tenant_ownership_trust_root_registry import GovernedTrustRootRegistry, SOLO_FOUNDER_TENANT


@pytest.fixture
def recovery():
    uri = os.environ.get("WILSY_ISSUE_300_REAL_MONGO_URI", "")
    parsed = urlsplit(uri)
    if parsed.hostname not in {"127.0.0.1", "localhost", "::1"} or parsed.port is None:
        pytest.fail("EXPLICIT_DISPOSABLE_LOOPBACK_REPLICA_SET_REQUIRED")
    client = MongoClient(uri, serverSelectionTimeoutMS=3000)
    hello = client.admin.command("hello")
    assert hello.get("setName") == "wilsyVendorCertRS" and hello.get("isWritablePrimary") is True
    db = client["founder_recovery_cert_" + uuid4().hex]
    try:
        # Reuse cryptographic test fixtures rather than introduce another claims
        # format. These roots are inserted ONLY into the generated test database.
        helpers = runpy.run_path(str(Path(__file__).parents[1] / "unit/test_tenant_ownership_signed_provider.py"))
        helpers["fixture"].__globals__["NOW"] = datetime.now(timezone.utc)
        _, _, _, root_records, issuer_keys, recovery_keys = helpers["fixture"]()
        for root in root_records.values():
            db.tenant_ownership_governed_trust_roots.insert_one(asdict(root))
        roots = GovernedTrustRootRegistry(db, None, read_only=True)
        registry = TenantOwnershipEvidenceRegistry(db.tenant_ownership_evidence_history, db.tenant_ownership_current)
        registry.ensure_indexes()
        RoleAssignmentRepository.ensure_indexes(db.role_assignments)
        TenantBusinessRoleRepository.ensure_indexes(db.tenant_business_roles)
        TenantBusinessRoleRepository.ensure_multi_capacity_indexes(db)
        now = datetime.now(timezone.utc)
        principal, tenant = signed.FOUNDER_PRINCIPAL, SOLO_FOUNDER_TENANT
        db.principal_authorities.insert_one({"principal_id": principal, "status": "ACTIVE", "revision": 0})
        db.principal_credentials.insert_one({"principal_id": principal,
            "normalized_email": "synthetic-founder@example.invalid",
            "password_hash": "$2b$12$" + "a" * 53, "credential_revision": 0, "mfa_enabled": True})
        db.tenant_memberships.insert_one({"principal_id": principal, "tenant_id": tenant,
                                         "status": "ACTIVE", "revision": 0})
        capacity = {"principal_id": principal, "tenant_id": tenant, "status": "ACTIVE", "revision": 0,
                    "effective_at": now - timedelta(days=1), "revoked_at": None}
        db.tenant_business_roles.insert_one({**capacity, "business_role": "tenant_owner"})
        for role in ("tenant_legal_partner", "tenant_hr_director", "tenant_hr_manager"):
            db.tenant_business_role_assignments.insert_one({**capacity, "business_role": role})
        for role in ("ENTERPRISE_ADMIN", "LEGAL_PARTNER", "PROJECTS_PLATFORM_OWNER",
                     "PROJECTS_PARTICIPANT_CONTRIBUTOR", "HR_DIRECTOR", "HR_MANAGER"):
            db.role_assignments.insert_one({"principal_id": principal, "tenant_id": tenant,
                                            "role_id": role, "status": "ACTIVE", "revision": 0})
        db.institutional_principal_designations.insert_one({"tenant_id": tenant, "principal_id": principal,
            "designation": "Founder", "state": "ACTIVE", "business_role": "tenant_owner", "grants_permissions": False})
        db.tenants.insert_one({"tenant_id": tenant, "name": "Synthetic certification company",
                               "industry": "Technology", "status": "ACTIVE", "created_at": now})
        db.global_principal_sessions.insert_one({"session_reference": "test-only-session",
            "principal_id": principal, "tenant_id": tenant, "business_role": "tenant_owner",
            "workspace_id": "WILSY_HEADQUARTERS", "credential_revision": 0,
            "membership_revision": 0, "capacity_revision": 0, "created_at": now,
            "expires_at": now + timedelta(hours=1), "revoked_at": None, "schema_version": 1})
        context = TenantAuthorizationContext(SovereignIdentity(
            identity_id=principal, tenant_id=tenant, username=None, email=None,
            auth_method="JWT", status=PrincipalStatus.ACTIVE, principal_scope="GLOBAL",
            workspace_id="WILSY_HEADQUARTERS", session_reference="test-only-session",
            membership_revision=0, capacity_revision=0), tenant,
            TenantAuthorizationDecision(True, TenantAuthorizationReason.AUTHORIZED,
                                        "tenant_owner", "ENTERPRISE_ADMIN"))

        def read_root(reference, at):
            with client.start_session() as session:
                with session.start_transaction():
                    return roots.current(reference, at=at, session=session)

        class Source:
            calls = 0
            fail = False
            barrier = None
            lock = Lock()

            def fetch(self, request):
                with self.lock:
                    self.calls += 1
                    if self.fail:
                        raise RuntimeError("synthetic provider unavailable")
                    helpers["claims"].__globals__["NOW"] = request.evaluated_at
                    body = helpers["claims"]()
                body["valid_until"] = (request.evaluated_at + timedelta(minutes=3)).isoformat()
                message = signed._message(signed._Claims.model_validate_json(json.dumps(body)))
                envelope = {"claims": body,
                    "issuer_signature": issuer_keys.private.sign(message).hex(),
                    "recovery_signature": recovery_keys.private.sign(message).hex()}
                if self.barrier is not None:
                    self.barrier.wait(timeout=10)
                return json.dumps(envelope).encode()

        source = Source()
        verifier = signed.SignedTenantOwnershipEvidenceVerifier(source=source,
            issuer_keys=issuer_keys, recovery_keys=recovery_keys, trust_root_reader=read_root,
            issuer_root_reference=helpers["ISSUER"], recovery_root_reference=helpers["RECOVERY"])
        lifecycle = TenantOwnershipLifecycleCommand(verifier=verifier, registry=registry,
            transfer_actor_authorizer=_RecoveryOnlyAdmission(), genesis_request_authorizer=_RecoveryOnlyAdmission(),
            trust_root_currentness=roots)
        service = FounderOwnerRecoveryTransaction(database=db, lifecycle=lifecycle)
        yield db, service, context, source
    finally:
        client.drop_database(db.name)
        client.close()


def snapshot(db):
    return {name: list(db[name].find({}).sort("_id", 1)) for name in (
        "role_assignments", "tenant_business_roles", "tenant_business_role_assignments",
        "principal_authorities", "principal_credentials", "tenant_memberships",
        "institutional_principal_designations", "tenants", "global_principal_sessions")}


def execute(service, context):
    return service.execute(authenticated=context, legal_entity_reference=signed.COMPANY_REGISTRATION)


def test_signed_recovery_atomic_readback_replay_and_existing_capacities(recovery):
    db, service, context, source = recovery
    before = snapshot(db)
    result = execute(service, context)
    assert len(result.ownership_evidence_id) == 128
    assert db.role_assignments.count_documents({"role_id": "TENANT_OWNER", "status": "ACTIVE"}) == 1
    assert db.tenant_ownership_current.count_documents({}) == 1
    assert db.tenant_ownership_evidence_history.count_documents({}) == 1
    assert service.reconcile(authenticated=context) == result
    source.fail = True
    assert execute(service, context) == result
    assert source.calls == 1
    after = snapshot(db)
    after["role_assignments"] = [row for row in after["role_assignments"] if row["role_id"] != "TENANT_OWNER"]
    assert after == before


def test_iam_failure_rolls_back_ownership_current_and_history(recovery, monkeypatch):
    db, service, context, _ = recovery
    before = snapshot(db)
    def fail(*args, **kwargs):
        raise RuntimeError("synthetic IAM persist failure")
    monkeypatch.setattr(RoleAssignmentRepository, "insert", fail)
    with pytest.raises(RuntimeError, match="IAM persist failure"):
        execute(service, context)
    assert db.tenant_ownership_current.count_documents({}) == 0
    assert db.tenant_ownership_evidence_history.count_documents({}) == 0
    assert snapshot(db) == before


def test_real_mfa_currentness_denies_before_provider_or_writes(recovery):
    db, service, context, source = recovery
    db.principal_credentials.update_one({"principal_id": signed.FOUNDER_PRINCIPAL}, {"$set": {"mfa_enabled": False}})
    with pytest.raises(FounderOwnerTransactionError, match="MFA_SESSION_NOT_CURRENT"):
        execute(service, context)
    assert source.calls == 0
    assert db.tenant_ownership_current.count_documents({}) == 0
    assert db.role_assignments.count_documents({"role_id": "TENANT_OWNER"}) == 0


def test_concurrent_identical_case_commits_one_assignment_and_receipt(recovery):
    db, service, context, source = recovery
    source.barrier = Barrier(2)
    with ThreadPoolExecutor(max_workers=2) as workers:
        futures = [workers.submit(execute, service, context) for _ in range(2)]
        results = [future.result(timeout=20) for future in futures]
    assert results[0] == results[1]
    assert db.role_assignments.count_documents({"role_id": "TENANT_OWNER"}) == 1
    assert db.tenant_ownership_current.count_documents({}) == 1
    assert db.tenant_ownership_evidence_history.count_documents({}) == 1
    assert source.calls == 2


def test_root_revocation_after_preflight_is_rechecked_at_actual_commit_time(recovery, monkeypatch):
    db, service, context, _ = recovery
    original = service._lifecycle.prepare
    def revoke_after_prepare(request):
        evidence = original(request)
        issuer = evidence.issuer_authority
        db.tenant_ownership_trust_root_events.insert_one({
            "trust_root_reference": issuer.trust_root_reference,
            "key_revision": issuer.key_revision, "event": "REVOKED",
            "effective_at": datetime.now(timezone.utc),
        })
        return evidence
    monkeypatch.setattr(service._lifecycle, "prepare", revoke_after_prepare)
    with pytest.raises(Exception, match="ISSUER_TRUST_ROOT_NOT_CURRENT"):
        execute(service, context)
    assert db.tenant_ownership_current.count_documents({}) == 0
    assert db.tenant_ownership_evidence_history.count_documents({}) == 0
    assert db.role_assignments.count_documents({"role_id": "TENANT_OWNER"}) == 0


def test_recovered_assignment_is_admitted_by_canonical_eos_permission_composer(recovery):
    db, service, context, _ = recovery
    def decide(permission, operation):
        return authorize_tenant_operation(
            principal_id=signed.FOUNDER_PRINCIPAL, tenant_id=SOLO_FOUNDER_TENANT,
            permission_id=permission, operation=operation, selected_business_role="tenant_owner",
            principal_repository=SimpleNamespace(resolve=partial(
                PrincipalAuthorityRepository.resolve, collection=db.principal_authorities)),
            membership_repository=SimpleNamespace(resolve=partial(
                TenantMembershipRepository.resolve, collection=db.tenant_memberships)),
            role_assignment_repository=SimpleNamespace(resolve=partial(
                RoleAssignmentRepository.resolve, collection=db.role_assignments)),
            business_role_repository=SimpleNamespace(resolve=partial(
                TenantBusinessRoleRepository.resolve_business_role, collection=db.tenant_business_roles)),
        )
    before = decide("platform_employer:corporate_evidence:read", "platform_employer_corporate_evidence_read")
    assert before.authorized is False
    execute(service, context)
    owner = decide("platform_employer:corporate_evidence:read", "platform_employer_corporate_evidence_read")
    assert owner.authorized is True and owner.authorization_role == "TENANT_OWNER"
    for permission, operation in (
        ("tenant:profile:read", "profile_read"),
        ("company_operating_document:read", "company_operating_document_read"),
        ("project:read", "project_list"),
    ):
        assert decide(permission, operation).authorized is True
    assert decide("company_operating_document:publish", "company_operating_document_publish").authorized is False
    assert decide("tenant:profile:read", "financial_execution").authorized is False


# ARTIFACT: tests/integration/test_founder_owner_recovery_runtime_real_mongo.py
# VERSION: v1.0.0
# AUTHORITY BOUNDARY: Disposable Mongo and synthetic signed claims; no production root/session/IAM claim.
# TENANT POSTURE: Exact scope inside generated disposable databases only.
# FAIL-CLOSED POSTURE: Missing writable approved replica set fails certification; no skip is a pass.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
