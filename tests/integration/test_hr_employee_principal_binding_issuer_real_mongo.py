"""TITLE: WILSY OS Independent Employee Identity Issuer Real Mongo Certificate
VERSION: v1.5.0-P0-ACCREDITATION-REVOCATION-READBACK-MONGO
AUTHORITY: Disposable transactional Mongo source and synthetic Ed25519 key.
EPITOME: Propose, submit, deny absent proof, independently verify signed claim,
         independently read binding and revoke without IAM grants.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_hr_employee_principal_binding_issuer_real_mongo.py
COLLABORATION / OWNERSHIP: Protected HR identity issuer router, external signer,
         workforce Gate 2 identity/currentness prerequisite.
CERTIFICATION / UPDATE DATE: 2026-12-04
CHANGELOG: v1.5.0-P0-ACCREDITATION-REVOCATION-READBACK-MONGO denies identity readback on independent external issuer accreditation withdrawal while trust key remains approved.
HISTORICAL CHANGELOG: v1.4.0-P0-ISSUANCE-AUDIT-READBACK-MONGO certifies four immutable command events with maker/checker actor/time/before-after and independent audit readback.
HISTORICAL CHANGELOG: v1.3.0-P0-ISSUED-IDENTITY-TO-HR03-POSITION-MONGO exercises issued signed identity through real-Mongo HR03 effective position readback, then denies receipt and binding revocation.
HISTORICAL CHANGELOG: v1.2.0-P0-ISSUER-RECEIPT-REVOCATION-READBACK checks independent signed binding readback fails when issuer receipt is revoked and returns only after current proof.
HISTORICAL CHANGELOG: v1.1.0-P0-PINNED-ED25519-TRUST-REAL-MONGO signs and independently reads exact approved trust key ID as part of Mongo issuer custody.
HISTORICAL CHANGELOG: v1.0.0-P0-SIGNED-IDENTITY-ISSUER-MONGO-CERT proves source+event
           atomicity, independent trust proof and revocation on replica set.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic opaque identities, disposable database.
TENANT BOUNDARY: Exact tenant/worker/employee, no production records.
AUTHORITY BOUNDARY: Calls test route functions with synthetic admitted contexts;
                    full HTTP authentication/browser gate remains separate.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

import base64
import json
import os
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from uuid import uuid4

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization
from fastapi import HTTPException
from pymongo import MongoClient

from tools.eos.api import hr_employee_principal_binding_router as issuer
from tools.eos.workforce.service.employee_identity_signature_verifier import SCHEMA
from tools.eos.workforce.service.identity_issuer_accreditation_currentness import (
    ACCREDITATIONS,
)
from hashlib import sha3_512
from tools.eos.workforce.service.employee_position_currentness_gate import (
    BINDINGS_COLLECTION, ASSIGNMENTS_COLLECTION, STRUCTURE_COLLECTION,
    require_effective_employee_position, EmployeePositionCurrentnessDenied,
)

URI = os.environ.get("TEST_VENDOR_MONGO_URI")
pytestmark = pytest.mark.skipif(
    not URI, reason="TEST_VENDOR_MONGO_URI unavailable",
)
TENANT = "wilsy-test-identity-bindings"


def principal(actor: str):
    return SimpleNamespace(
        tenant_id=TENANT, identity=SimpleNamespace(identity_id=actor),
    )


def test_signed_employee_link_source_transaction_readback_and_revocation(monkeypatch):
    client = MongoClient(URI, serverSelectionTimeoutMS=5000)
    name = "wilsy_hr_identity_issuer_" + uuid4().hex
    database = client[name]
    monkeypatch.setattr(issuer, "get_client", lambda: client)
    monkeypatch.setattr(issuer, "get_database", lambda: database)
    try:
        now = datetime.now(timezone.utc)
        database[issuer.EMPLOYEES_COLLECTION].insert_one({
            "tenantId": TENANT, "employeeId": "employee-A",
            "isActive": True, "deletedAt": None,
        })
        database["principal_authorities"].insert_one({
            "principal_id": "worker-A", "status": "ACTIVE", "revision": 0,
        })
        database["tenant_memberships"].insert_one({
            "tenant_id": TENANT, "principal_id": "worker-A",
            "status": "ACTIVE", "revision": 0,
        })
        proposed = issuer.propose_binding(
            issuer.BindingProposal(
                employee_id="employee-A", principal_id="worker-A",
                evidence_reference="independent-receipt-reference-A",
                effective_from=(now - timedelta(days=1)).date(),
                reason="Propose verified employee identity from governed records",
            ),
            "independent-proposal-0001", principal("maker-A"),
        )
        assert proposed["status"] == "DRAFT"
        assert database[BINDINGS_COLLECTION].count_documents({}) == 0
        submitted = issuer.submit_binding(
            proposed["proposal_id"],
            issuer.BindingRevision(
                expected_revision=1, reason="Send to independent checker"),
            "independent-submission-0001", principal("maker-A"),
        )
        assert submitted["status"] == "SUBMITTED"
        with pytest.raises(HTTPException) as denied:
            issuer.decide_binding(
                proposed["proposal_id"],
                issuer.BindingDecision(
                    expected_revision=2, decision="VERIFY",
                    reason="Independent issuer evidence must exist",
                ),
                "independent-decision-0001", principal("checker-A"),
            )
        assert denied.value.status_code == 409
        assert database[BINDINGS_COLLECTION].count_documents({}) == 0
        assert database[issuer._PROPOSALS].find_one({
            "tenant_id": TENANT, "proposal_id": proposed["proposal_id"],
        })["status"] == "SUBMITTED"

        private = Ed25519PrivateKey.generate()
        claim = {
            "schema": SCHEMA, "tenant_id": TENANT, "employee_id": "employee-A",
            "principal_id": "worker-A",
            "evidence_reference": "independent-receipt-reference-A",
            "issuer_id": "external-identity-issuer-A",
            "trust_key_id": "independent-trust-key-A",
            "verified_at": (now - timedelta(minutes=5)).isoformat(),
            "expires_at": (now + timedelta(hours=2)).isoformat(),
            "identity_proof_method": "REGULATED_EID_HIGH_ASSURANCE",
        }
        signature = base64.b64encode(private.sign(json.dumps(
            claim, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
        ).encode("utf-8"))).decode()
        database[issuer._IDENTITY_EVIDENCE].insert_one({
            "tenant_id": TENANT, "employee_id": "employee-A",
            "principal_id": "worker-A", "status": "VERIFIED",
            "evidence_reference": "independent-receipt-reference-A",
            "issuer_id": "external-identity-issuer-A",
            "claim": claim, "signature_base64": signature,
        })
        database[issuer._IDENTITY_TRUST].insert_one({
            "tenant_id": TENANT, "issuer_id": "external-identity-issuer-A",
            "trust_key_id": "independent-trust-key-A", "status": "APPROVED",
            "approved_by": "separate-trust-governor",
            "created_by": "separate-trust-maker",
            "external_verified_by": "external-accreditor",
            "accreditation_reference": "separate-accreditation-001",
            "public_key_sha3_512": sha3_512(
                private.public_key().public_bytes(
                    encoding=serialization.Encoding.Raw,
                    format=serialization.PublicFormat.Raw,
                ),
            ).hexdigest(),
            "effective_from": now - timedelta(days=1),
            "expires_at": now + timedelta(days=1),
            "public_key_base64": base64.b64encode(private.public_key().public_bytes(
                encoding=serialization.Encoding.Raw,
                format=serialization.PublicFormat.Raw,
            )).decode(),
        })
        database[ACCREDITATIONS].insert_one({
            "tenant_id": TENANT,
            "issuer_id": "external-identity-issuer-A",
            "accreditation_reference": "separate-accreditation-001",
            "public_key_sha3_512": sha3_512(
                private.public_key().public_bytes(
                    encoding=serialization.Encoding.Raw,
                    format=serialization.PublicFormat.Raw,
                ),
            ).hexdigest(),
            "status": "VERIFIED", "verified_by": "external-accreditor",
            "expires_at": now + timedelta(days=2),
        })
        with pytest.raises(HTTPException) as self_denied:
            issuer.decide_binding(
                proposed["proposal_id"],
                issuer.BindingDecision(
                    expected_revision=2, decision="VERIFY",
                    reason="Maker cannot approve their own link",
                ),
                "independent-decision-0002", principal("maker-A"),
            )
        assert self_denied.value.status_code == 403
        certified = issuer.decide_binding(
            proposed["proposal_id"],
            issuer.BindingDecision(
                expected_revision=2, decision="VERIFY",
                reason="Approved independent signed identity evidence",
            ),
            "independent-decision-0003", principal("checker-A"),
        )
        assert certified["status"] == "VERIFIED"
        assert certified["employee_admitted"] is False
        assert certified["iam_granted"] is False
        assert database[BINDINGS_COLLECTION].count_documents({
            "tenant_id": TENANT, "status": "VERIFIED",
        }) == 1
        evidence = issuer.read_verified_employee_binding(
            "employee-A", principal("checker-A"),
        )
        assert evidence["principal_id"] == "worker-A"
        assert evidence["binding_revision"] == 1
        assert evidence["evidence_fingerprint"] == database[BINDINGS_COLLECTION].find_one({
            "tenant_id": TENANT, "employee_id": "employee-A",
        })["evidence_fingerprint"]
        assert len(evidence["evidence_fingerprint"]) == 128
        assert evidence["proof_current"] is True
        database[ACCREDITATIONS].update_one({
            "tenant_id": TENANT,
            "issuer_id": "external-identity-issuer-A",
        }, {"$set": {"status": "REVOKED"}})
        with pytest.raises(HTTPException) as unaccredited:
            issuer.read_verified_employee_binding(
                "employee-A", principal("checker-A"),
            )
        assert unaccredited.value.status_code == 409
        database[ACCREDITATIONS].update_one({
            "tenant_id": TENANT,
            "issuer_id": "external-identity-issuer-A",
        }, {"$set": {"status": "VERIFIED"}})

        # Bridge the newly verified identity to the existing governed HR03
        # position source. Synthetic records remain inside this disposable DB.
        database[ASSIGNMENTS_COLLECTION].insert_one({
            "tenant_id": TENANT, "employee_id": "employee-A",
            "status": "ACTIVE", "position_id": "position-A",
            "department_id": "department-A",
            "effective_from": (now - timedelta(days=1)).date().isoformat(),
            "revision": 1, "decision_id": "synthetic-HR03-decision-1",
        })
        database[STRUCTURE_COLLECTION].insert_many([{
            "tenant_id": TENANT, "kind": "POSITION", "record_id": "position-A",
            "status": "APPROVED", "department_id": "department-A",
            "effective_from": (now - timedelta(days=1)).date().isoformat(),
        }, {
            "tenant_id": TENANT, "kind": "DEPARTMENT",
            "record_id": "department-A", "status": "APPROVED",
            "effective_from": (now - timedelta(days=1)).date().isoformat(),
        }])
        with client.start_session() as session:
            position = session.with_transaction(
                lambda tx: require_effective_employee_position(
                    tenant_id=TENANT, principal_id="worker-A",
                    database=database, session=tx, observed_at=now,
                )
            )
        assert position["employee_id"] == "employee-A"
        assert position["position_id"] == "position-A"
        assert position["assignment_revision"] == 1

        database[issuer._IDENTITY_EVIDENCE].update_one({
            "tenant_id": TENANT, "employee_id": "employee-A",
        }, {"$set": {"status": "REVOKED"}})
        with pytest.raises(HTTPException) as proof_revoked:
            issuer.read_verified_employee_binding(
                "employee-A", principal("checker-A"),
            )
        assert proof_revoked.value.status_code == 409
        with client.start_session() as session:
            with pytest.raises(EmployeePositionCurrentnessDenied):
                session.with_transaction(
                    lambda tx: require_effective_employee_position(
                        tenant_id=TENANT, principal_id="worker-A",
                        database=database, session=tx, observed_at=now,
                    )
                )
        database[issuer._IDENTITY_EVIDENCE].update_one({
            "tenant_id": TENANT, "employee_id": "employee-A",
        }, {"$set": {"status": "VERIFIED"}})

        with pytest.raises(HTTPException):
            issuer.decide_binding(
                proposed["proposal_id"],
                issuer.BindingDecision(
                    expected_revision=2, decision="VERIFY",
                    reason="Replay with new key must not issue new link",
                ),
                "independent-decision-0004", principal("checker-A"),
            )
        revoked = issuer.revoke_verified_binding(
            "employee-A",
            issuer.BindingRevision(
                expected_revision=1, reason="Independent identity link withdrawn"),
            "independent-revocation-0001", principal("checker-B"),
        )
        assert revoked["status"] == "REVOKED"
        with client.start_session() as session:
            with pytest.raises(EmployeePositionCurrentnessDenied):
                session.with_transaction(
                    lambda tx: require_effective_employee_position(
                        tenant_id=TENANT, principal_id="worker-A",
                        database=database, session=tx, observed_at=now,
                    )
                )
        assert database[BINDINGS_COLLECTION].find_one({
            "tenant_id": TENANT, "employee_id": "employee-A",
        })["revision"] == 2
        with pytest.raises(HTTPException) as not_found:
            issuer.read_verified_employee_binding(
                "employee-A", principal("checker-A"),
            )
        assert not_found.value.status_code == 404
        assert database[issuer._EVENTS].count_documents({"tenant_id": TENANT}) == 4
        history = issuer.read_binding_audit(
            proposed["proposal_id"], principal("checker-A"),
        )
        assert history["schema"] == "WILSY-HR-IDENTITY-BINDING-AUDIT/V1"
        assert [event["action"] for event in history["events"]] == [
            "PROPOSE", "SUBMIT", "DECIDE", "REVOKE",
        ]
        assert [(event["before_status"], event["after_status"])
                for event in history["events"]] == [
            ("ABSENT", "DRAFT"), ("DRAFT", "SUBMITTED"),
            ("SUBMITTED", "VERIFIED"), ("VERIFIED", "REVOKED"),
        ]
        assert [event["actor_id"] for event in history["events"]] == [
            "maker-A", "maker-A", "checker-A", "checker-B",
        ]
        assert all(len(event["fingerprint"]) == 128 for event in history["events"])
        assert all(event["tenant_id"] == TENANT for event in history["events"])

    finally:
        client.drop_database(name)
        client.close()


# ARTIFACT: tests/integration/test_hr_employee_principal_binding_issuer_real_mongo.py
# VERSION: v1.5.0-P0-ACCREDITATION-REVOCATION-READBACK-MONGO
# AUTHORITY BOUNDARY: Disposable source-only test, not external issuer enrollment.
# TENANT POSTURE: Exact test tenant/employee/principal.
# FAIL-CLOSED POSTURE: No signed proof, self decision or stale revision succeeds.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
