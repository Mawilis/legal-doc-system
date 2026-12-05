"""TITLE: WILSY OS Effective-Dated Employee Position Evidence Certification
VERSION: v1.3.0-P0-EXTERNAL-ACCREDITATION-REVOCATION-CERT
AUTHORITY: Synthetic read-only HR and verified identity binding source contract.
EPITOME: Proves exact tenant/principal/employee and approved dated HR
         position; no claim of actual employee admission or issued identity link.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_employee_position_currentness_gate.py
COLLABORATION / OWNERSHIP: Employee position currentness source and HR03.
CERTIFICATION / UPDATE DATE: 2026-12-04
CHANGELOG: v1.3.0-P0-EXTERNAL-ACCREDITATION-REVOCATION-CERT denies employee work on independent accreditation withdrawal, expiry or pinned key fingerprint drift.
HISTORICAL CHANGELOG: v1.2.0-P0-LIVE-SIGNED-RECEIPT-REVOCATION-CERT verifies independently signed live Ed25519 receipt is required; revoked receipt, signature tamper and subject tamper deny employee work.
HISTORICAL CHANGELOG: v1.1.0-P0-ISSUER-TRUST-EXPIRY-CURRENTNESS-CERT verifies expired proof, withdrawn issuer trust, trust expiry and missing provenance deny active employee work.
HISTORICAL CHANGELOG: v1.0.1-P0-IDENTITY-COLLISION-DATE-CERT adds cross-principal verified employee link collision and malformed date denial tests.
HISTORICAL CHANGELOG: v1.0.0-P0-EMPLOYEE-POSITION-CONJUNCTION-UNIT-CERT verifies
           status, ambiguity, tenant, effective dates and missing mapping denial.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic opaque ids only.
TENANT BOUNDARY: Exact tenant on every source call.
AUTHORITY BOUNDARY: Read-only evidence; never grant IAM or employment.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from copy import deepcopy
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

from tools.eos.workforce.service.employee_position_currentness_gate import (
    EmployeePositionCurrentnessDenied, require_effective_employee_position,
    BINDINGS_COLLECTION, ASSIGNMENTS_COLLECTION, STRUCTURE_COLLECTION,
    EMPLOYEES_COLLECTION, TRUST_COLLECTION, RECEIPTS_COLLECTION,
)

NOW = datetime(2026, 12, 4, 12, tzinfo=timezone.utc)


class Cursor(list):
    def limit(self, count):
        return Cursor(self[:count])


class Collection:
    def __init__(self, records):
        self.records = records
        self.queries = []

    def find(self, query, projection, *, session):
        assert session is not None
        self.queries.append(dict(query))
        return Cursor([
            deepcopy(row) for row in self.records
            if all(row.get(k) == v for k, v in query.items())
        ])

    def find_one(self, query, projection, *, session):
        assert session is not None
        self.queries.append(dict(query))
        return next((deepcopy(row) for row in self.records
                     if all(row.get(k) == v for k, v in query.items())), None)


def sources():
    private = Ed25519PrivateKey.from_private_bytes(bytes([17]) * 32)
    claim = {
        "schema": SCHEMA, "tenant_id": "tenant-a",
        "employee_id": "employee-a", "principal_id": "worker-a",
        "evidence_reference": "governed-identity-link-1",
        "issuer_id": "issuer-a", "trust_key_id": "key-a",
        "identity_proof_method": "GOVERNMENT_DOCUMENT_AND_LIVENESS",
        "verified_at": (NOW - timedelta(hours=1)).isoformat(),
        "expires_at": (NOW + timedelta(days=2)).isoformat(),
    }
    material = json.dumps(claim, sort_keys=True, separators=(",", ":"),
                          ensure_ascii=False).encode("utf-8")
    fingerprint = sha3_512(material).hexdigest()
    signature = base64.b64encode(private.sign(material)).decode()
    public_key = base64.b64encode(private.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )).decode()
    return {
        BINDINGS_COLLECTION: Collection([{
            "tenant_id": "tenant-a", "principal_id": "worker-a",
            "employee_id": "employee-a", "status": "VERIFIED",
            "revision": 1, "effective_from": "2026-12-01",
            "effective_until": None, "verified_by": "independent-checker",
            "verification_reference": "governed-identity-link-1",
            "evidence_fingerprint": fingerprint,
            "proof_expires_at": NOW + timedelta(days=2),
            "proof_issuer_id": "issuer-a", "trust_key_id": "key-a",
            "created_by": "maker-a",
        }]),
        TRUST_COLLECTION: Collection([{
            "tenant_id": "tenant-a", "issuer_id": "issuer-a",
            "trust_key_id": "key-a", "status": "APPROVED",
            "approved_by": "independent-trust-governor",
            "created_by": "trust-maker",
            "external_verified_by": "outside-accreditor",
            "accreditation_reference": "verified-provider-record",
            "public_key_sha3_512": sha3_512(
                private.public_key().public_bytes(
                    encoding=serialization.Encoding.Raw,
                    format=serialization.PublicFormat.Raw,
                ),
            ).hexdigest(),
            "public_key_base64": public_key,
            "effective_from": NOW - timedelta(days=2),
            "expires_at": NOW + timedelta(days=3),
        }]),
        ACCREDITATIONS: Collection([{
            "tenant_id": "tenant-a", "issuer_id": "issuer-a",
            "accreditation_reference": "verified-provider-record",
            "public_key_sha3_512": sha3_512(
                private.public_key().public_bytes(
                    encoding=serialization.Encoding.Raw,
                    format=serialization.PublicFormat.Raw,
                ),
            ).hexdigest(),
            "status": "VERIFIED", "verified_by": "outside-accreditor",
            "expires_at": NOW + timedelta(days=3),
        }]),
        RECEIPTS_COLLECTION: Collection([{
            "tenant_id": "tenant-a", "principal_id": "worker-a",
            "employee_id": "employee-a",
            "evidence_reference": "governed-identity-link-1",
            "issuer_id": "issuer-a", "status": "VERIFIED",
            "claim": claim, "signature_base64": signature,
        }]),
        EMPLOYEES_COLLECTION: Collection([{
            "tenantId": "tenant-a", "employeeId": "employee-a",
            "isActive": True, "deletedAt": None,
        }]),
        ASSIGNMENTS_COLLECTION: Collection([{
            "tenant_id": "tenant-a", "employee_id": "employee-a",
            "status": "ACTIVE", "position_id": "position-a",
            "department_id": "department-a",
            "effective_from": "2026-12-02", "revision": 2,
            "decision_id": "governed-decision-1",
        }]),
        STRUCTURE_COLLECTION: Collection([{
            "tenant_id": "tenant-a", "record_id": "position-a",
            "kind": "POSITION", "status": "APPROVED",
            "effective_from": "2026-12-01",
            "department_id": "department-a",
        }, {
            "tenant_id": "tenant-a", "record_id": "department-a",
            "kind": "DEPARTMENT", "status": "APPROVED",
            "effective_from": "2026-12-01",
        }]),
    }


def proof(db):
    return require_effective_employee_position(
        tenant_id="tenant-a", principal_id="worker-a",
        database=db, session=object(), observed_at=NOW,
    )


def test_exact_verified_dated_chain_is_read_only_and_scoped():
    db = sources()
    outcome = proof(db)
    assert outcome == {
        "employee_id": "employee-a", "position_id": "position-a",
        "department_id": "department-a", "assignment_revision": 2,
        "binding_revision": 1, "effective_at": "2026-12-04",
    }
    assert all(
        entry.get("tenant_id", entry.get("tenantId")) == "tenant-a"
        for collection in db.values() for entry in collection.queries
    )
    assert db[BINDINGS_COLLECTION].queries[0]["principal_id"] == "worker-a"
    assert not any(hasattr(collection, "insert_one") for collection in db.values())


@pytest.mark.parametrize("collection,field,value", [
    (BINDINGS_COLLECTION, "status", "PENDING"),
    (BINDINGS_COLLECTION, "effective_from", "2026-12-10"),
    (BINDINGS_COLLECTION, "effective_until", "2026-12-04"),
    (BINDINGS_COLLECTION, "verified_by", "worker-a"),
    (BINDINGS_COLLECTION, "verification_reference", ""),
    (BINDINGS_COLLECTION, "revision", 0),
    (EMPLOYEES_COLLECTION, "isActive", False),
    (ASSIGNMENTS_COLLECTION, "status", "RELEASED"),
    (ASSIGNMENTS_COLLECTION, "effective_from", "2026-12-10"),
    (ASSIGNMENTS_COLLECTION, "decision_id", ""),
    (STRUCTURE_COLLECTION, "status", "DRAFT"),
    (STRUCTURE_COLLECTION, "effective_from", "2026-12-10"),
])
def test_unapproved_future_released_or_unverified_source_denied(collection, field, value):
    db = sources()
    db[collection].records[0][field] = value
    with pytest.raises(EmployeePositionCurrentnessDenied):
        proof(db)


def test_expired_signed_proof_or_revoked_issuer_trust_denies():
    db = sources()
    db[BINDINGS_COLLECTION].records[0]["proof_expires_at"] = NOW
    with pytest.raises(EmployeePositionCurrentnessDenied):
        proof(db)
    db = sources()
    db[TRUST_COLLECTION].records[0]["status"] = "REVOKED"
    with pytest.raises(EmployeePositionCurrentnessDenied):
        proof(db)
    db = sources()
    db[TRUST_COLLECTION].records[0]["expires_at"] = NOW
    with pytest.raises(EmployeePositionCurrentnessDenied):
        proof(db)
    db = sources()
    db[BINDINGS_COLLECTION].records[0].pop("proof_issuer_id")
    with pytest.raises(EmployeePositionCurrentnessDenied):
        proof(db)


def test_independent_receipt_revocation_or_signature_tamper_freezes_work():
    db = sources()
    db[RECEIPTS_COLLECTION].records[0]["status"] = "REVOKED"
    with pytest.raises(EmployeePositionCurrentnessDenied):
        proof(db)
    db = sources()
    db[RECEIPTS_COLLECTION].records[0]["signature_base64"] = "A" * 88
    with pytest.raises(EmployeePositionCurrentnessDenied):
        proof(db)
    db = sources()
    db[RECEIPTS_COLLECTION].records[0]["claim"]["employee_id"] = "foreign"
    with pytest.raises(EmployeePositionCurrentnessDenied):
        proof(db)


def test_external_issuer_accreditation_withdrawal_freezes_position():
    db = sources()
    db[ACCREDITATIONS].records[0]["status"] = "REVOKED"
    with pytest.raises(EmployeePositionCurrentnessDenied):
        proof(db)
    db = sources()
    db[ACCREDITATIONS].records[0]["expires_at"] = NOW
    with pytest.raises(EmployeePositionCurrentnessDenied):
        proof(db)
    db = sources()
    db[ACCREDITATIONS].records[0]["public_key_sha3_512"] = "b" * 128
    with pytest.raises(EmployeePositionCurrentnessDenied):
        proof(db)


def test_missing_binding_and_ambiguous_employee_principal_deny():
    db = sources()
    db[BINDINGS_COLLECTION].records.clear()
    with pytest.raises(EmployeePositionCurrentnessDenied):
        proof(db)
    db = sources()
    db[BINDINGS_COLLECTION].records.append(deepcopy(db[BINDINGS_COLLECTION].records[0]))
    with pytest.raises(EmployeePositionCurrentnessDenied):
        proof(db)


def test_second_principal_claiming_same_employee_id_denied():
    db = sources()
    other = deepcopy(db[BINDINGS_COLLECTION].records[0])
    other["principal_id"] = "foreign-worker"
    db[BINDINGS_COLLECTION].records.append(other)
    with pytest.raises(EmployeePositionCurrentnessDenied):
        proof(db)


@pytest.mark.parametrize("bad_date", ["not-a-date", "2026-13-90", "2026-12-4"])
def test_noncanonical_or_invalid_identity_date_denied(bad_date):
    db = sources()
    db[BINDINGS_COLLECTION].records[0]["effective_from"] = bad_date
    with pytest.raises(EmployeePositionCurrentnessDenied):
        proof(db)


def test_cross_tenant_identity_and_assignment_cannot_pass():
    db = sources()
    db[ASSIGNMENTS_COLLECTION].records[0]["tenant_id"] = "foreign-tenant"
    with pytest.raises(EmployeePositionCurrentnessDenied):
        proof(db)
    db = sources()
    db[BINDINGS_COLLECTION].records[0]["tenant_id"] = "foreign-tenant"
    with pytest.raises(EmployeePositionCurrentnessDenied):
        proof(db)


def test_wrong_department_and_missing_approved_position_denied():
    db = sources()
    db[STRUCTURE_COLLECTION].records[0]["department_id"] = "other-department"
    with pytest.raises(EmployeePositionCurrentnessDenied):
        proof(db)
    db = sources()
    db[STRUCTURE_COLLECTION].records.pop(0)
    with pytest.raises(EmployeePositionCurrentnessDenied):
        proof(db)


def test_invalid_inputs_do_not_query_any_records():
    db = sources()
    with pytest.raises(EmployeePositionCurrentnessDenied):
        require_effective_employee_position(
            tenant_id="tenant-a", principal_id="worker-a",
            database=db, session=None, observed_at=NOW,
        )
    with pytest.raises(EmployeePositionCurrentnessDenied):
        require_effective_employee_position(
            tenant_id="tenant-a", principal_id="worker-a",
            database=db, session=object(),
            observed_at=datetime(2026, 12, 4),
        )
    assert all(not entry.queries for entry in db.values())


# ARTIFACT: tests/unit/test_employee_position_currentness_gate.py
# VERSION: v1.3.0-P0-EXTERNAL-ACCREDITATION-REVOCATION-CERT
# AUTHORITY BOUNDARY: Synthetic source checks, not HR employee admission.
# TENANT POSTURE: Exact principal, employee and source tenant.
# FAIL-CLOSED POSTURE: Absent/future/released/ambiguous/unverified deny.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
