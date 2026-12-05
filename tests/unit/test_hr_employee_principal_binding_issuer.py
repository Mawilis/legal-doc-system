"""TITLE: WILSY OS Independent Employee Principal Binding Issuer Tests
VERSION: v1.5.2-P0-CURRENT-ISSUER-GATE-PRECEDENCE
AUTHORITY: Synthetic source commands only; not production identity evidence.
EPITOME: Independent maker/checker, verified external evidence, strict tenant,
         no trust without receipt and no implicit employee/IAM admission.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr_employee_principal_binding_issuer.py
COLLABORATION / OWNERSHIP: HR binding router and Gate 2 position currentness.
CERTIFICATION / UPDATE DATE: 2026-12-04
CHANGELOG: v1.5.2-P0-CURRENT-ISSUER-GATE-PRECEDENCE distinguishes current accreditation refusal from cryptographic evidence refusal in negative tests; both must 409 and perform no binding write.
HISTORICAL CHANGELOG: v1.5.1-P0-BOUNDED-ACCREDITATION-QUERY-MOCK models bounded Mongo find().limit() for independently verified issuer accreditation rather than silently treating a missing mock as a denied source.
HISTORICAL CHANGELOG: v1.5.0-P0-EXTERNAL-ACCREDITATION-ISSUANCE-CERT proves external issuer accreditation withdrawal blocks independent identity issue even when approved signing key remains.
HISTORICAL CHANGELOG: v1.4.0-P0-ISSUER-KEY-PIN-TEST includes signed issuer key ID to guarantee exact independently approved Ed25519 trust selection.
HISTORICAL CHANGELOG: v1.3.0-P0-IDENTITY-ATTESTATION-TAMPER-CERT denies forged signature, unapproved trust, wrong signed subject, expiry and checker self-issuer.
HISTORICAL CHANGELOG: v1.2.0-P0-ED25519-IDENTITY-ISSUANCE-CERT signs synthetic exact employee claim with Ed25519 and tests approved trust proof before identity binding.
HISTORICAL CHANGELOG: v1.1.1-P0-SOURCE-CAS-UNIT-FAKE-PARITY makes unit source mock apply real Mongo $set/$inc CAS changes before testing stale revocation.
HISTORICAL CHANGELOG: v1.1.0-P0-IDENTITY-ISSUER-REVOCATION-CERT certifies exact-revision protected binding revocation and prevents verifier self-revocation.
HISTORICAL CHANGELOG: v1.0.0-P0-HR-IDENTITY-ISSUER-ADVERSARIAL certifies independent
           checker/source evidence and no privileged self-verification.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Opaque synthetic references only.
TENANT BOUNDARY: Exact source tenant, employee, principal.
AUTHORITY BOUNDARY: No authorization, admission or employee relationship granted.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
import base64
import json
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization
from tools.eos.workforce.service.employee_identity_signature_verifier import SCHEMA
from tools.eos.workforce.service.identity_issuer_accreditation_currentness import (
    ACCREDITATIONS,
)
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from tools.eos.api import hr_employee_principal_binding_router as subject

NOW = datetime(2026, 12, 4, 10, tzinfo=timezone.utc)


class Cursor(list):
    def limit(self, count):
        return Cursor(self[:count])


class Collection:
    def __init__(self, rows=()):
        self.rows = list(rows)
        self.inserts = []
        self.updates = []

    def find(self, query, projection=None, *, session=None):
        assert session is not None
        return Cursor([
            row for row in self.rows
            if all(row.get(k) == value for k, value in query.items())
        ])

    def find_one(self, query, projection=None, *, session=None):
        def matches(row, filter_):
            return all(
                any(matches(row, clause) for clause in value)
                if key == "$or" else row.get(key) == value
                for key, value in filter_.items()
            )
        return next((row for row in self.rows if matches(row, query)), None)

    def insert_one(self, row, *, session):
        self.inserts.append(row)
        self.rows.append(row)

    def update_one(self, query, update, *, session):
        self.updates.append((query, update))
        row = self.find_one(query, session=session)
        if row is None:
            return SimpleNamespace(modified_count=0)
        row.update(update.get("$set", {}))
        for key, delta in update.get("$inc", {}).items():
            row[key] = row[key] + delta
        return SimpleNamespace(modified_count=1)


def context(actor):
    return SimpleNamespace(tenant_id="tenant-A",
        identity=SimpleNamespace(identity_id=actor))


def sources(*, issuer=True, actor="checker-A"):
    proposed = Collection([{
        "tenant_id": "tenant-A", "proposal_id": "HIB-001", "employee_id": "employee-A",
        "principal_id": "worker-A", "created_by": "manager-A",
        "submitted_by": "manager-A", "status": "SUBMITTED", "revision": 2,
        "effective_from": "2026-12-01",
        "evidence_reference": "certified-source-receipt-1",
    }])
    bindings = Collection()
    private_key = Ed25519PrivateKey.from_private_bytes(b"\x11" * 32)
    claim = {
        "schema": SCHEMA, "tenant_id": "tenant-A",
        "employee_id": "employee-A", "principal_id": "worker-A",
        "evidence_reference": "certified-source-receipt-1",
        "issuer_id": "issuer-independent",
        "trust_key_id": "independent-key-A",
        "identity_proof_method": "GOVERNMENT_DOCUMENT_AND_LIVENESS",
        "verified_at": (NOW - timedelta(minutes=30)).isoformat(),
        "expires_at": (NOW + timedelta(days=1)).isoformat(),
    }
    signature = base64.b64encode(private_key.sign(json.dumps(
        claim, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
    ).encode())).decode()
    public_key = base64.b64encode(private_key.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )).decode()
    db = {
        subject.EMPLOYEES_COLLECTION: Collection([{
            "tenantId": "tenant-A", "employeeId": "employee-A",
            "isActive": True, "deletedAt": None,
        }]),
        "principal_authorities": Collection([{
            "principal_id": "worker-A", "status": "ACTIVE",
        }]),
        "tenant_memberships": Collection([{
            "tenant_id": "tenant-A", "principal_id": "worker-A", "status": "ACTIVE",
        }]),
        subject._IDENTITY_EVIDENCE: Collection([{
            "tenant_id": "tenant-A", "employee_id": "employee-A",
            "principal_id": "worker-A", "evidence_reference":
                "certified-source-receipt-1", "status": "VERIFIED",
            "issuer_id": "issuer-independent", "claim": claim,
            "signature_base64": signature,
        }] if issuer else []),
        subject._IDENTITY_TRUST: Collection([{
            "tenant_id": "tenant-A",
            "issuer_id": "issuer-independent",
            "trust_key_id": "independent-key-A",
            "status": "APPROVED", "approved_by": "trust-governor",
            "effective_from": NOW - timedelta(days=1),
            "expires_at": NOW + timedelta(days=2),
            "public_key_base64": public_key,
            "public_key_sha3_512": __import__("hashlib").sha3_512(
                private_key.public_key().public_bytes(
                    encoding=serialization.Encoding.Raw,
                    format=serialization.PublicFormat.Raw,
                ),
            ).hexdigest(),
            "accreditation_reference": "independent-accreditation-A",
            "external_verified_by": "outside-accreditor",
            "created_by": "separate-trust-maker",
        }]),
        ACCREDITATIONS: Collection([{
            "tenant_id": "tenant-A",
            "issuer_id": "issuer-independent",
            "accreditation_reference": "independent-accreditation-A",
            "public_key_sha3_512": __import__("hashlib").sha3_512(
                private_key.public_key().public_bytes(
                    encoding=serialization.Encoding.Raw,
                    format=serialization.PublicFormat.Raw,
                ),
            ).hexdigest(),
            "status": "VERIFIED", "verified_by": "outside-accreditor",
            "expires_at": NOW + timedelta(days=3),
        }]),
    }
    return db, proposed, bindings


def install(monkeypatch, db, proposals, bindings):
    seen = []
    def run(*, context, key, action, payload, callback):
        seen.append((action, context.tenant_id, context.identity.identity_id))
        return callback(db, proposals, bindings, object(), context.tenant_id,
                        context.identity.identity_id)
    monkeypatch.setattr(subject, "_command", run)
    monkeypatch.setattr(subject, "_now", lambda: NOW)
    return seen


def decision():
    return subject.BindingDecision(expected_revision=2, decision="VERIFY",
                                   reason="Independent identity proof verified")


def test_verification_requires_independent_preexisting_identity_receipt(monkeypatch):
    db, proposals, bindings = sources(issuer=False)
    install(monkeypatch, db, proposals, bindings)
    with pytest.raises(HTTPException) as error:
        subject.decide_binding("HIB-001", decision(), "idempotent-checker-001",
                               context("checker-A"))
    assert error.value.status_code == 409
    assert error.value.detail == "HR_IDENTITY_INDEPENDENT_EVIDENCE_REQUIRED"
    assert bindings.inserts == [] and proposals.updates == []


@pytest.mark.parametrize("actor", ["manager-A", "worker-A"])
def test_maker_or_subject_cannot_self_verify(monkeypatch, actor):
    db, proposals, bindings = sources()
    install(monkeypatch, db, proposals, bindings)
    with pytest.raises(HTTPException) as error:
        subject.decide_binding("HIB-001", decision(), "idempotent-checker-001",
                               context(actor))
    assert error.value.status_code == 403
    assert bindings.inserts == []


def test_separate_checker_issues_only_identity_link_not_employment_or_iam(monkeypatch):
    db, proposals, bindings = sources()
    observed = install(monkeypatch, db, proposals, bindings)
    receipt = subject.decide_binding(
        "HIB-001", decision(), "idempotent-checker-001", context("checker-A"))
    assert receipt["status"] == "VERIFIED"
    assert receipt["employee_admitted"] is False
    assert receipt["iam_granted"] is False
    assert len(bindings.inserts) == 1
    assert bindings.inserts[0]["tenant_id"] == "tenant-A"
    assert bindings.inserts[0]["employee_id"] == "employee-A"
    assert bindings.inserts[0]["principal_id"] == "worker-A"
    assert bindings.inserts[0]["verified_by"] == "checker-A"
    assert observed == [("DECIDE", "tenant-A", "checker-A")]


@pytest.mark.parametrize("tamper", [
    "signature", "issuer_trust", "subject", "expired", "self_issuer",
])
def test_signed_receipt_cannot_be_forged_or_reused(monkeypatch, tamper):
    db, proposals, bindings = sources()
    evidence = db[subject._IDENTITY_EVIDENCE].rows[0]
    trust = db[subject._IDENTITY_TRUST].rows[0]
    if tamper == "signature":
        evidence["signature_base64"] = "A" * 88
    elif tamper == "issuer_trust":
        trust["status"] = "PENDING"
    elif tamper == "subject":
        evidence["claim"]["principal_id"] = "other-worker"
    elif tamper == "expired":
        evidence["claim"]["expires_at"] = (NOW - timedelta(days=1)).isoformat()
    elif tamper == "self_issuer":
        evidence["claim"]["issuer_id"] = "checker-A"
        evidence["issuer_id"] = "checker-A"
        trust["issuer_id"] = "checker-A"
    install(monkeypatch, db, proposals, bindings)
    with pytest.raises(HTTPException) as error:
        subject.decide_binding("HIB-001", decision(),
                               "idempotent-checker-001", context("checker-A"))
    assert error.value.status_code == 409
    # Accreditation currentness is checked before cryptographic evidence.
    # Both conditions must return 409 without binding any principal.
    expected = (
        "HR_IDENTITY_EXTERNAL_ACCREDITATION_NOT_CURRENT"
        if tamper in {"issuer_trust", "self_issuer"}
        else "HR_IDENTITY_INDEPENDENT_EVIDENCE_REQUIRED"
    )
    assert error.value.detail == expected
    assert bindings.inserts == []


def test_external_accreditation_withdrawal_denies_identity_issuance(monkeypatch):
    db, proposals, bindings = sources()
    db[ACCREDITATIONS].rows[0]["status"] = "REVOKED"
    install(monkeypatch, db, proposals, bindings)
    with pytest.raises(HTTPException, match="EXTERNAL_ACCREDITATION_NOT_CURRENT"):
        subject.decide_binding(
            "HIB-001", decision(), "idempotent-checker-001",
            context("checker-A"),
        )
    assert bindings.rows == []


def test_changed_tenant_or_missing_subject_denied(monkeypatch):
    db, proposals, bindings = sources()
    db["tenant_memberships"].rows[0]["tenant_id"] = "foreign"
    install(monkeypatch, db, proposals, bindings)
    with pytest.raises(HTTPException, match="HR_IDENTITY_SUBJECT_NOT_ACTIVE"):
        subject.decide_binding("HIB-001", decision(), "idempotent-checker-001",
                               context("checker-A"))
    assert bindings.inserts == []


def test_propose_is_only_draft_and_submission_requires_exact_maker(monkeypatch):
    db, proposals, bindings = sources()
    proposals.rows.clear()
    install(monkeypatch, db, proposals, bindings)
    draft = subject.BindingProposal(
        employee_id="employee-A", principal_id="worker-A",
        evidence_reference="certified-source-receipt-1",
        effective_from=date(2026, 12, 1),
        reason="Establish source-backed worker identity",
    )
    created = subject.propose_binding(
        draft, "idempotent-maker-001", context("manager-A"))
    assert created["status"] == "DRAFT"
    assert bindings.inserts == []
    with pytest.raises(HTTPException, match="HR_IDENTITY_SUBMISSION_NOT_CURRENT"):
        subject.submit_binding(
            created["proposal_id"],
            subject.BindingRevision(expected_revision=1,
                                    reason="Submit to independent checker"),
            "idempotent-maker-002", context("other-manager"),
        )


def test_revocation_freezes_identity_without_deleting_audit_or_granting_iam(monkeypatch):
    db, proposals, bindings = sources()
    install(monkeypatch, db, proposals, bindings)
    subject.decide_binding("HIB-001", decision(), "idempotent-checker-001",
                           context("checker-A"))
    assert bindings.rows[0]["status"] == "VERIFIED"
    revoked = subject.revoke_verified_binding(
        "employee-A",
        subject.BindingRevision(expected_revision=1,
            reason="Independent verification evidence withdrawn"),
        "idempotent-revoke-001", context("checker-B"),
    )
    assert revoked["status"] == "REVOKED"
    assert revoked["revision"] == 2
    assert revoked["iam_revoked"] is False
    assert bindings.updates[0][1]["$set"]["status"] == "REVOKED"
    assert bindings.updates[0][1]["$inc"]["revision"] == 1
    with pytest.raises(HTTPException, match="HR_IDENTITY_REVOCATION_NOT_CURRENT"):
        subject.revoke_verified_binding(
            "employee-A",
            subject.BindingRevision(expected_revision=2,
                reason="Attempt duplicate revocation"),
            "idempotent-revoke-002", context("checker-B"),
        )


def test_identity_verifier_cannot_self_revoke(monkeypatch):
    db, proposals, bindings = sources()
    install(monkeypatch, db, proposals, bindings)
    subject.decide_binding("HIB-001", decision(), "idempotent-checker-001",
                           context("checker-A"))
    with pytest.raises(HTTPException) as error:
        subject.revoke_verified_binding(
            "employee-A", subject.BindingRevision(expected_revision=1,
                reason="Attempt self revocation"),
            "idempotent-revoke-001", context("checker-A"),
        )
    assert error.value.status_code == 403
    assert bindings.updates == []


# ARTIFACT: tests/unit/test_hr_employee_principal_binding_issuer.py
# VERSION: v1.5.2-P0-CURRENT-ISSUER-GATE-PRECEDENCE
# AUTHORITY BOUNDARY: No unverified evidence or self-checker issues identity.
# TENANT POSTURE: Exact tenant, independently verified subject source.
# FAIL-CLOSED POSTURE: Absent evidence/maker mismatch prevents binding write.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
