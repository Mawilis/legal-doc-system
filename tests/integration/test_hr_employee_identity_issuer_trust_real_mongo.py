"""TITLE: WILSY OS External Identity Trust Enrollment Real Mongo Certificate
VERSION: v1.2.0-P0-TAMPERED-TRUST-AUDIT-DENIAL-MONGO
AUTHORITY: Disposable replica-set Mongo, synthetic issuer proof and accreditation.
EPITOME: Confirm no approved trust without accreditation; atomic maker proposal,
         independent checker approval, revocation and actor/time audit readback.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_hr_employee_identity_issuer_trust_real_mongo.py
COLLABORATION / OWNERSHIP: HR independent issuer trust router, employee
         binding signed-claim verification and workforce position currentness.
CERTIFICATION / UPDATE DATE: 2026-12-04
CHANGELOG: v1.2.0-P0-TAMPERED-TRUST-AUDIT-DENIAL-MONGO asserts deleting independent decision event prevents a trustworthy issuer trust audit readback.
HISTORICAL CHANGELOG: v1.1.0-P0-CURRENT-ACCREDITATION-READBACK-MONGO verifies protected current trust readback and independent accreditation withdrawal denial before key revocation.
HISTORICAL CHANGELOG: v1.0.0-P0-EXTERNAL-ISSUER-TRUST-TRANSACTION-CERT certifies
           source issuance, denied missing accreditation, custody and CAS.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic issuer/key and isolated test database.
TENANT BOUNDARY: Exact test tenant and protected checker decisions.
AUTHORITY BOUNDARY: No real external enrollment, identity or IAM grant.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

import base64
import hashlib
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

from tools.eos.api import hr_employee_identity_issuer_trust_router as trust_router

URI = os.environ.get("TEST_VENDOR_MONGO_URI")
pytestmark = pytest.mark.skipif(
    not URI, reason="TEST_VENDOR_MONGO_URI unavailable",
)
TENANT = "wilsy-test-independent-issuer-trust"


def auth(actor: str):
    return SimpleNamespace(
        tenant_id=TENANT, identity=SimpleNamespace(identity_id=actor),
    )


def test_real_mongo_accredited_issuer_approval_revocation_and_custody(monkeypatch):
    client = MongoClient(URI, serverSelectionTimeoutMS=5000)
    name = "wilsy_issuer_trust_" + uuid4().hex
    db = client[name]
    monkeypatch.setattr(trust_router, "get_client", lambda: client)
    monkeypatch.setattr(trust_router, "get_database", lambda: db)
    try:
        now = datetime.now(timezone.utc)
        begin = now - timedelta(hours=2)
        end = now + timedelta(days=2)
        private = Ed25519PrivateKey.generate()
        public = private.public_key().public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw,
        )
        digest = hashlib.sha3_512(public).hexdigest()
        claim = {
            "schema": "WILSY-HR-ISSUER-POSSESSION/V1",
            "tenant_id": TENANT, "issuer_id": "external-provider-A",
            "trust_key_id": "external-key-A", "public_key_sha3_512": digest,
            "accreditation_reference": "external-accreditation-reference-A",
            "effective_from": begin.isoformat(), "expires_at": end.isoformat(),
        }
        signature = base64.b64encode(private.sign(json.dumps(
            claim, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
        ).encode("utf-8"))).decode()
        proposed = trust_router.propose_trust(
            trust_router.TrustProposal(
                issuer_id="external-provider-A",
                trust_key_id="external-key-A",
                public_key_base64=base64.b64encode(public).decode(),
                proof_of_possession_base64=signature,
                accreditation_reference="external-accreditation-reference-A",
                effective_from=begin, expires_at=end,
                reason="Approve external identity provider public signing key",
            ), "issuer-trust-proposal-0001", auth("maker-A"),
        )
        assert proposed["status"] == "SUBMITTED"
        assert db[trust_router.TRUST].count_documents({}) == 0
        decision = trust_router.TrustDecision(
            expected_revision=1, decision="APPROVE",
            reason="Independently approve external identity signing authority",
        )
        with pytest.raises(HTTPException) as absent:
            trust_router.decide_trust(
                proposed["proposal_id"], decision,
                "issuer-trust-decision-0001", auth("checker-A"),
            )
        assert absent.value.status_code == 409
        assert db[trust_router.TRUST].count_documents({}) == 0
        assert db[trust_router.EVENTS].count_documents({}) == 1

        db[trust_router.ACCREDITATIONS].insert_one({
            "tenant_id": TENANT, "issuer_id": "external-provider-A",
            "accreditation_reference": "external-accreditation-reference-A",
            "public_key_sha3_512": digest, "status": "VERIFIED",
            "verified_by": "external-governor-A",
            "expires_at": now + timedelta(days=3),
        })
        with pytest.raises(HTTPException) as maker:
            trust_router.decide_trust(
                proposed["proposal_id"], decision,
                "issuer-trust-decision-0002", auth("maker-A"),
            )
        assert maker.value.status_code == 403
        approved = trust_router.decide_trust(
            proposed["proposal_id"], decision,
            "issuer-trust-decision-0003", auth("checker-A"),
        )
        assert approved["status"] == "APPROVED"
        assert approved["iam_granted"] is False
        actual = db[trust_router.TRUST].find_one({
            "tenant_id": TENANT, "issuer_id": "external-provider-A",
            "trust_key_id": "external-key-A",
        })
        assert actual["status"] == "APPROVED"
        assert actual["public_key_sha3_512"] == digest
        assert actual["approved_by"] == "checker-A"
        assert actual["external_verified_by"] == "external-governor-A"
        current = trust_router.read_current_issuer_trust(
            "external-provider-A", "external-key-A", auth("checker-A"),
        )
        assert current["status"] == "APPROVED"
        assert current["accreditation_status"] == "VERIFIED"
        assert current["public_key_sha3_512"] == digest
        db[trust_router.ACCREDITATIONS].update_one({
            "tenant_id": TENANT, "issuer_id": "external-provider-A",
        }, {"$set": {"status": "REVOKED"}})
        with pytest.raises(HTTPException) as withdrawn:
            trust_router.read_current_issuer_trust(
                "external-provider-A", "external-key-A", auth("checker-A"),
            )
        assert withdrawn.value.status_code == 409
        db[trust_router.ACCREDITATIONS].update_one({
            "tenant_id": TENANT, "issuer_id": "external-provider-A",
        }, {"$set": {"status": "VERIFIED"}})

        with pytest.raises(HTTPException):
            trust_router.decide_trust(
                proposed["proposal_id"], decision,
                "issuer-trust-decision-0004", auth("checker-A"),
            )
        with pytest.raises(HTTPException) as same_checker:
            trust_router.revoke_trust(
                "external-provider-A", "external-key-A",
                trust_router.TrustRevocation(
                    expected_revision=1,
                    reason="Independent revocation requires new reviewer",
                ), "issuer-trust-revoke-0001", auth("checker-A"),
            )
        assert same_checker.value.status_code == 403
        revoked = trust_router.revoke_trust(
            "external-provider-A", "external-key-A",
            trust_router.TrustRevocation(
                expected_revision=1,
                reason="External issuer key no longer authorized for verification",
            ), "issuer-trust-revoke-0002", auth("checker-B"),
        )
        assert revoked["status"] == "REVOKED"
        with pytest.raises(HTTPException) as trust_revoked:
            trust_router.read_current_issuer_trust(
                "external-provider-A", "external-key-A", auth("checker-B"),
            )
        assert trust_revoked.value.status_code == 409

        assert db[trust_router.TRUST].find_one({
            "tenant_id": TENANT, "issuer_id": "external-provider-A",
        })["revision"] == 2
        audit = trust_router.read_trust_history(
            proposed["proposal_id"], auth("checker-B"),
        )
        assert [event["action"] for event in audit["events"]] == [
            "PROPOSE", "DECIDE", "REVOKE",
        ]
        assert [(event["before_status"], event["after_status"])
                for event in audit["events"]] == [
            ("ABSENT", "SUBMITTED"), ("SUBMITTED", "APPROVED"),
            ("APPROVED", "REVOKED"),
        ]
        assert [event["actor_id"] for event in audit["events"]] == [
            "maker-A", "checker-A", "checker-B",
        ]
        assert all(
            isinstance(event["occurred_at"], datetime)
            and len(event["fingerprint"]) == 128
            for event in audit["events"]
        )
        assert audit["latest_status"] == "REVOKED"
        # Adversarial disposable-db mutation must not produce a plausible
        # audited lifecycle: a missing independent decision fails readback.
        db[trust_router.EVENTS].delete_one({
            "tenant_id": TENANT, "proposal_id": proposed["proposal_id"],
            "action": "DECIDE",
        })
        with pytest.raises(HTTPException) as tampered:
            trust_router.read_trust_history(
                proposed["proposal_id"], auth("checker-B"),
            )
        assert tampered.value.status_code == 503
        assert tampered.value.detail == "HR_IDENTITY_TRUST_AUDIT_SOURCE_INVALID"

    finally:
        client.drop_database(name)
        client.close()


# ARTIFACT: tests/integration/test_hr_employee_identity_issuer_trust_real_mongo.py
# VERSION: v1.2.0-P0-TAMPERED-TRUST-AUDIT-DENIAL-MONGO
# AUTHORITY BOUNDARY: Disposable source proof only, no genuine accreditation.
# TENANT POSTURE: Strict tenant-scoped synthetic issuer history.
# FAIL-CLOSED POSTURE: No accreditation or independent checker => no trust.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
