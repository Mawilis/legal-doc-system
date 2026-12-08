"""TITLE: WILSY OS Independent Issuer Trust Governance Unit Certification
VERSION: v1.0.0-P0-ISSUER-TRUST-MAKER-CHECKER-CERT
AUTHORITY: Synthetic independent third-party accreditation and Ed25519 test key.
EPITOME: Key possession does not equal trust, maker/checker independence,
         accreditation prerequisite, exact CAS and independent revocation.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr_employee_identity_issuer_trust_router.py
COLLABORATION / OWNERSHIP: HR issuer trust API, identity signature verifier.
CERTIFICATION / UPDATE DATE: 2026-12-04
CHANGELOG: v1.0.0-P0-ISSUER-TRUST-MAKER-CHECKER-CERT validates independent
           accreditation, self-decision denials, tampering and key revocation.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic keys and opaque evidence.
TENANT BOUNDARY: Exact tenant; no real identity enrollment.
AUTHORITY BOUNDARY: No IAM, employee admission or external trust fabricated.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

import base64
import hashlib
import json
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization
from fastapi import HTTPException

from tools.eos.api import hr_employee_identity_issuer_trust_router as subject

NOW = datetime(2026, 12, 4, 12, tzinfo=timezone.utc)


class Collection:
    def __init__(self, rows=()):
        self.rows = list(rows)
        self.updates = []

    def find_one(self, query, projection=None, *, session=None):
        return next((r for r in self.rows if all(r.get(k) == v for k, v in query.items())), None)

    def insert_one(self, row, *, session):
        self.rows.append(row)

    def update_one(self, query, update, *, session):
        row = self.find_one(query, session=session)
        if row is None:
            return SimpleNamespace(modified_count=0)
        self.updates.append((query, update))
        row.update(update.get("$set", {}))
        for k, step in update.get("$inc", {}).items():
            row[k] = row[k] + step
        return SimpleNamespace(modified_count=1)


def principal(actor):
    return SimpleNamespace(
        tenant_id="tenant-a", identity=SimpleNamespace(identity_id=actor),
    )


def source(monkeypatch):
    signing_key = Ed25519PrivateKey.from_private_bytes(bytes([13]) * 32)
    public = signing_key.public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw,
    )
    digest = hashlib.sha3_512(public).hexdigest()
    start = NOW - timedelta(hours=2)
    end = NOW + timedelta(days=2)
    claim = {
        "schema": "WILSY-HR-ISSUER-POSSESSION/V1",
        "tenant_id": "tenant-a", "issuer_id": "provider-a",
        "trust_key_id": "key-a", "public_key_sha3_512": digest,
        "accreditation_reference": "independent-accreditation-a",
        "effective_from": start.isoformat(), "expires_at": end.isoformat(),
    }
    signature = base64.b64encode(signing_key.sign(json.dumps(
        claim, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
    ).encode())).decode()
    body = subject.TrustProposal(
        issuer_id="provider-a", trust_key_id="key-a",
        public_key_base64=base64.b64encode(public).decode(),
        proof_of_possession_base64=signature,
        accreditation_reference="independent-accreditation-a",
        effective_from=start, expires_at=end,
        reason="Enroll externally accredited provider key",
    )
    proposals, trusts = Collection(), Collection()
    db = {
        subject.ACCREDITATIONS: Collection([{
            "tenant_id": "tenant-a", "issuer_id": "provider-a",
            "accreditation_reference": "independent-accreditation-a",
            "public_key_sha3_512": digest, "status": "VERIFIED",
            "verified_by": "outside-assessor",
            "expires_at": NOW + timedelta(days=4),
        }]),
    }
    calls = []
    def run(*, context, key, action, payload, change):
        result, before = change(
            db, proposals, trusts, object(),
            context.tenant_id, context.identity.identity_id,
        )
        calls.append((action, before, result["status"], context.identity.identity_id))
        return result
    monkeypatch.setattr(subject, "_command", run)
    monkeypatch.setattr(subject, "_now", lambda: NOW)
    return body, db, proposals, trusts, calls


def propose(body):
    return subject.propose_trust(body, "issuer-trust-00001", principal("maker-a"))


def decide(pid, who="checker-a", action="APPROVE"):
    return subject.decide_trust(
        pid,
        subject.TrustDecision(
            expected_revision=1, decision=action,
            reason="Independently certify issuer public key governance",
        ), "issuer-trust-00002", principal(who),
    )


def test_independently_approved_accredited_key_and_revoke(monkeypatch):
    body, db, proposals, trusts, calls = source(monkeypatch)
    proposed = propose(body)
    assert proposed["status"] == "SUBMITTED"
    assert not trusts.rows
    approved = decide(proposed["proposal_id"])
    assert approved["status"] == "APPROVED"
    assert approved["iam_granted"] is False
    assert len(trusts.rows) == 1
    assert trusts.rows[0]["approved_by"] == "checker-a"
    assert trusts.rows[0]["public_key_sha3_512"] == db[
        subject.ACCREDITATIONS].rows[0]["public_key_sha3_512"]
    with pytest.raises(HTTPException, match="TRUST_REVOCATION_INDEPENDENCE_REQUIRED"):
        subject.revoke_trust(
            "provider-a", "key-a",
            subject.TrustRevocation(
                expected_revision=1, reason="Revoke compromised issuer signing key",
            ), "issuer-trust-00003", principal("checker-a"),
        )
    revoked = subject.revoke_trust(
        "provider-a", "key-a",
        subject.TrustRevocation(
            expected_revision=1, reason="Withdraw independently approved key",
        ), "issuer-trust-00004", principal("checker-b"),
    )
    assert revoked["status"] == "REVOKED"
    assert trusts.rows[0]["status"] == "REVOKED"
    assert trusts.rows[0]["revision"] == 2
    assert calls == [
        ("PROPOSE", "ABSENT", "SUBMITTED", "maker-a"),
        ("DECIDE", "SUBMITTED", "APPROVED", "checker-a"),
        ("REVOKE", "APPROVED", "REVOKED", "checker-b"),
    ]


def test_key_possession_alone_never_grants_issuer_trust(monkeypatch):
    body, db, proposals, trusts, calls = source(monkeypatch)
    proposal = propose(body)
    db[subject.ACCREDITATIONS].rows.clear()
    with pytest.raises(HTTPException, match="EXTERNAL_ACCREDITATION_REQUIRED"):
        decide(proposal["proposal_id"])
    assert trusts.rows == []


def test_maker_cannot_approve_and_external_verifier_cannot_be_checker(monkeypatch):
    body, db, proposals, trusts, calls = source(monkeypatch)
    proposal = propose(body)
    with pytest.raises(HTTPException, match="TRUST_INDEPENDENCE_REQUIRED"):
        decide(proposal["proposal_id"], "maker-a")
    db[subject.ACCREDITATIONS].rows[0]["verified_by"] = "checker-a"
    with pytest.raises(HTTPException, match="EXTERNAL_ACCREDITATION_INVALID"):
        decide(proposal["proposal_id"])
    assert trusts.rows == []


def test_invalid_key_possession_does_not_create_proposal(monkeypatch):
    body, db, proposals, trusts, calls = source(monkeypatch)
    bad = body.model_copy(update={
        "proof_of_possession_base64": "A" * 88,
    })
    with pytest.raises(HTTPException, match="POSSESSION_INVALID"):
        propose(bad)
    assert not proposals.rows


def test_cross_tenant_accreditation_is_not_admitted(monkeypatch):
    body, db, proposals, trusts, calls = source(monkeypatch)
    proposal = propose(body)
    db[subject.ACCREDITATIONS].rows[0]["tenant_id"] = "foreign"
    with pytest.raises(HTTPException, match="EXTERNAL_ACCREDITATION_REQUIRED"):
        decide(proposal["proposal_id"])


# ARTIFACT: tests/unit/test_hr_employee_identity_issuer_trust_router.py
# VERSION: v1.0.0-P0-ISSUER-TRUST-MAKER-CHECKER-CERT
# AUTHORITY BOUNDARY: Source checks are synthetic, no external issuer enrolled.
# TENANT POSTURE: Exact tenant, maker, checker and external verifier.
# FAIL-CLOSED POSTURE: No approved external accreditation => no trusted key.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
