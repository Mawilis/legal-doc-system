"""TITLE: WILSY OS Effective Employee Position Read Gate Real Mongo Certificate
VERSION: v1.3.0-P0-EXTERNAL-ISSUER-REVOCATION-MONGO
AUTHORITY: Disposable replica-set source read integrity, not identity issuance.
EPITOME: Test exact tenant/worker/employee binding and approved dated HR graph
         under caller-owned Mongo transactions, including release and ambiguity.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_employee_position_currentness_real_mongo.py
COLLABORATION / OWNERSHIP: HR03 assignment, employee directory, W3B and module
         recipient admission; dedicated exact-head workforce certification.
CERTIFICATION / UPDATE DATE: 2026-12-04
CHANGELOG: v1.3.0-P0-EXTERNAL-ISSUER-REVOCATION-MONGO certifies real Mongo employee task currentness denial on external accreditation status withdrawal.
HISTORICAL CHANGELOG: v1.2.0-P0-REAL-MONGO-SIGNED-RECEIPT-REVOCATION verifies cryptographically signed current identity receipt and immediate revocation denial under real Mongo session.
HISTORICAL CHANGELOG: v1.1.0-P0-MONGO-TRUST-REVOCATION-CERT verifies current trust prerequisite and revoked issuer denial under real Mongo source readback.
HISTORICAL CHANGELOG: v1.0.0-P0-EFFECTIVE-POSITION-REAL-MONGO demonstrates read-only
           exact-current HR graph prerequisite without real employment issuance.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic principals and disposable database only.
TENANT BOUNDARY: Exact tenant on every Mongo read; false foreign matches deny.
AUTHORITY BOUNDARY: Tests prerequisite only; no IAM or employee admission.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from uuid import uuid4
import base64
import json
from hashlib import sha3_512
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization
from tools.eos.workforce.service.employee_identity_signature_verifier import SCHEMA
from tools.eos.workforce.service.identity_issuer_accreditation_currentness import (
    ACCREDITATIONS,
)

import pytest
from pymongo import MongoClient

from tools.eos.workforce.service.employee_position_currentness_gate import (
    BINDINGS_COLLECTION, EMPLOYEES_COLLECTION, ASSIGNMENTS_COLLECTION,
    STRUCTURE_COLLECTION, TRUST_COLLECTION, RECEIPTS_COLLECTION,
    EmployeePositionCurrentnessDenied,
    require_effective_employee_position,
)

URI = os.environ.get("TEST_VENDOR_MONGO_URI")
pytestmark = pytest.mark.skipif(
    not URI, reason="TEST_VENDOR_MONGO_URI not configured"
)
NOW = datetime(2026, 12, 4, 12, tzinfo=timezone.utc)


def test_real_mongo_verified_employee_position_and_revocation_denial():
    client = MongoClient(URI, serverSelectionTimeoutMS=5000)
    name = "employee_position_cert_" + uuid4().hex
    db = client[name]
    try:
        # Synthetic source fixtures are inserted for THIS disposable test only.
        # This never asserts a live HR identity issuer or real employee admission.
        signing_key = Ed25519PrivateKey.from_private_bytes(bytes([17]) * 32)
        claim = {
            "schema": SCHEMA, "tenant_id": "tenant-a",
            "principal_id": "principal-a", "employee_id": "employee-a",
            "evidence_reference": "synthetic-governed-evidence-1",
            "issuer_id": "issuer-A", "trust_key_id": "key-A",
            "identity_proof_method": "REGULATED_EID_HIGH_ASSURANCE",
            "verified_at": (NOW - timedelta(hours=1)).isoformat(),
            "expires_at": (NOW + timedelta(days=2)).isoformat(),
        }
        material = json.dumps(claim, sort_keys=True, separators=(",", ":"),
                              ensure_ascii=False).encode("utf-8")
        signature = base64.b64encode(signing_key.sign(material)).decode()
        fingerprint = sha3_512(material).hexdigest()
        db[BINDINGS_COLLECTION].insert_one({
            "tenant_id": "tenant-a", "principal_id": "principal-a",
            "employee_id": "employee-a", "status": "VERIFIED",
            "verified_by": "independent-checker", "revision": 1,
            "verification_reference": "synthetic-governed-evidence-1",
            "effective_from": "2026-12-01", "effective_until": None,
            "evidence_fingerprint": fingerprint,
            "created_by": "manager-A",
            "proof_expires_at": NOW + timedelta(days=2),
            "proof_issuer_id": "issuer-A", "trust_key_id": "key-A",
        })
        db[TRUST_COLLECTION].insert_one({
            "tenant_id": "tenant-a", "issuer_id": "issuer-A",
            "trust_key_id": "key-A", "status": "APPROVED",
            "approved_by": "trust-governor-A",
            "created_by": "trust-maker-A",
            "external_verified_by": "external-accreditor-A",
            "accreditation_reference": "external-accreditation-A",
            "public_key_sha3_512": sha3_512(
                signing_key.public_key().public_bytes(
                    encoding=serialization.Encoding.Raw,
                    format=serialization.PublicFormat.Raw,
                ),
            ).hexdigest(),
            "public_key_base64": base64.b64encode(
                signing_key.public_key().public_bytes(
                    encoding=serialization.Encoding.Raw,
                    format=serialization.PublicFormat.Raw,
                ),
            ).decode(),
            "effective_from": NOW - timedelta(days=1),
            "expires_at": NOW + timedelta(days=3),
        })
        db[ACCREDITATIONS].insert_one({
            "tenant_id": "tenant-a", "issuer_id": "issuer-A",
            "accreditation_reference": "external-accreditation-A",
            "public_key_sha3_512": sha3_512(
                signing_key.public_key().public_bytes(
                    encoding=serialization.Encoding.Raw,
                    format=serialization.PublicFormat.Raw,
                ),
            ).hexdigest(),
            "status": "VERIFIED", "verified_by": "external-accreditor-A",
            "expires_at": NOW + timedelta(days=3),
        })
        db[RECEIPTS_COLLECTION].insert_one({
            "tenant_id": "tenant-a", "principal_id": "principal-a",
            "employee_id": "employee-a",
            "evidence_reference": "synthetic-governed-evidence-1",
            "issuer_id": "issuer-A", "status": "VERIFIED",
            "claim": claim, "signature_base64": signature,
        })
        db[EMPLOYEES_COLLECTION].insert_one({
            "tenantId": "tenant-a", "employeeId": "employee-a",
            "isActive": True, "deletedAt": None,
        })
        db[ASSIGNMENTS_COLLECTION].insert_one({
            "tenant_id": "tenant-a", "employee_id": "employee-a",
            "status": "ACTIVE", "position_id": "position-a",
            "department_id": "department-a", "effective_from": "2026-12-02",
            "revision": 2, "decision_id": "synthetic-decision-1",
        })
        db[STRUCTURE_COLLECTION].insert_many([{
            "tenant_id": "tenant-a", "kind": "POSITION",
            "record_id": "position-a", "status": "APPROVED",
            "effective_from": "2026-12-01",
            "department_id": "department-a",
        }, {
            "tenant_id": "tenant-a", "kind": "DEPARTMENT",
            "record_id": "department-a", "status": "APPROVED",
            "effective_from": "2026-12-01",
        }])
        with client.start_session() as session:
            result = session.with_transaction(
                lambda tx: require_effective_employee_position(
                    tenant_id="tenant-a", principal_id="principal-a",
                    database=db, session=tx, observed_at=NOW,
                )
            )
            assert result["position_id"] == "position-a"
            assert result["assignment_revision"] == 2
            with pytest.raises(EmployeePositionCurrentnessDenied):
                session.with_transaction(
                    lambda tx: require_effective_employee_position(
                        tenant_id="foreign-tenant", principal_id="principal-a",
                        database=db, session=tx, observed_at=NOW,
                    )
                )
            with pytest.raises(EmployeePositionCurrentnessDenied):
                session.with_transaction(
                    lambda tx: require_effective_employee_position(
                        tenant_id="tenant-a", principal_id="other-principal",
                        database=db, session=tx, observed_at=NOW,
                    )
                )
            db[ACCREDITATIONS].update_one(
                {"tenant_id": "tenant-a", "issuer_id": "issuer-A"},
                {"$set": {"status": "REVOKED"}},
            )
            with pytest.raises(EmployeePositionCurrentnessDenied):
                session.with_transaction(
                    lambda tx: require_effective_employee_position(
                        tenant_id="tenant-a", principal_id="principal-a",
                        database=db, session=tx, observed_at=NOW,
                    )
                )
            db[ACCREDITATIONS].update_one(
                {"tenant_id": "tenant-a", "issuer_id": "issuer-A"},
                {"$set": {"status": "VERIFIED"}},
            )
            db[RECEIPTS_COLLECTION].update_one(
                {"tenant_id": "tenant-a", "principal_id": "principal-a"},
                {"$set": {"status": "REVOKED"}},
            )
            with pytest.raises(EmployeePositionCurrentnessDenied):
                session.with_transaction(
                    lambda tx: require_effective_employee_position(
                        tenant_id="tenant-a", principal_id="principal-a",
                        database=db, session=tx, observed_at=NOW,
                    )
                )
            db[RECEIPTS_COLLECTION].update_one(
                {"tenant_id": "tenant-a", "principal_id": "principal-a"},
                {"$set": {"status": "VERIFIED"}},
            )
            db[TRUST_COLLECTION].update_one(
                {"tenant_id": "tenant-a", "issuer_id": "issuer-A"},
                {"$set": {"status": "REVOKED"}},
            )
            with pytest.raises(EmployeePositionCurrentnessDenied):
                session.with_transaction(
                    lambda tx: require_effective_employee_position(
                        tenant_id="tenant-a", principal_id="principal-a",
                        database=db, session=tx, observed_at=NOW,
                    )
                )
            db[TRUST_COLLECTION].update_one(
                {"tenant_id": "tenant-a", "issuer_id": "issuer-A"},
                {"$set": {"status": "APPROVED"}},
            )
            db[ASSIGNMENTS_COLLECTION].update_one(
                {"tenant_id": "tenant-a", "employee_id": "employee-a"},
                {"$set": {"status": "RELEASED"}},
            )
            with pytest.raises(EmployeePositionCurrentnessDenied):
                session.with_transaction(
                    lambda tx: require_effective_employee_position(
                        tenant_id="tenant-a", principal_id="principal-a",
                        database=db, session=tx, observed_at=NOW,
                    )
                )
            db[ASSIGNMENTS_COLLECTION].update_one(
                {"tenant_id": "tenant-a", "employee_id": "employee-a"},
                {"$set": {"status": "ACTIVE"}},
            )
            db[BINDINGS_COLLECTION].insert_one({
                "tenant_id": "tenant-a", "principal_id": "other-principal",
                "employee_id": "employee-a", "status": "VERIFIED",
                "verified_by": "independent-checker", "revision": 1,
                "verification_reference": "synthetic-conflicting-link",
                "effective_from": "2026-12-01", "effective_until": None,
            })
            with pytest.raises(EmployeePositionCurrentnessDenied):
                session.with_transaction(
                    lambda tx: require_effective_employee_position(
                        tenant_id="tenant-a", principal_id="principal-a",
                        database=db, session=tx, observed_at=NOW,
                    )
                )
    finally:
        client.drop_database(name)
        client.close()


# ARTIFACT: tests/integration/test_employee_position_currentness_real_mongo.py
# VERSION: v1.3.0-P0-EXTERNAL-ISSUER-REVOCATION-MONGO
# AUTHORITY BOUNDARY: Disposable source test, no identity issuer certified.
# TENANT POSTURE: Exact source tenant, worker and employee.
# FAIL-CLOSED POSTURE: Foreign, released and duplicate identity links deny.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
