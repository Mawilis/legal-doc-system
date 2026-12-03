"""TITLE: WILSY OS HR23 Issuance Completion Regression
VERSION: v1.0.1-SOVEREIGN-AUDIT
AUTHORITY: Synthetic tests only; no live employment authority
EPITOME: Synthetic exact-source unsigned-draft custody completion and tamper denial.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr23_employment_agreement_issuance_completion.py
COLLABORATION / OWNERSHIP: Protected custody completion and release-gate unit tests.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.0.1-SOVEREIGN-AUDIT supplies mandatory sovereign source metadata
without changing institutional execution semantics or synthetic test assertions.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No employee personal data or signed-document claim.
TENANT BOUNDARY: Exact tenant and agreement source references; no cross-tenant grants.
AUTHORITY BOUNDARY: Unsigned draft/lease evidence is not an employee signature.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
import pytest
from fastapi import HTTPException

from tools.eos.saas.hr import employment_agreement_issuance_completion as subject
from tools.eos.saas.hr.employment_agreement_issuance_lease import (
    IssuanceLease, RUNNING,
)
from tools.eos.saas.hr.employment_agreement_s3_custody import DraftCustodyEvidence

TENANT = "WILSYTENANT-4CD2FZ4O"
FEI = "FEI-" + "A"*32
FAG = "FAG-" + "B"*32
FAI = "FAI-" + "C"*32
NOW = datetime.now(timezone.utc)
LEASE = IssuanceLease(FAI,"lease-token",NOW + timedelta(minutes=4),1)


class Rows:
    def __init__(self, rows=()):
        self.rows = [dict(item) for item in rows]

    @staticmethod
    def matches(row, query):
        for key, value in query.items():
            if isinstance(value, dict) and "$gt" in value:
                if row.get(key) is None or row[key] <= value["$gt"]:
                    return False
            elif row.get(key) != value:
                return False
        return True

    def find_one(self, query, session=None):
        return next((r for r in self.rows if self.matches(r,query)),None)

    def update_one(self, query, update, session=None):
        row = self.find_one(query, session)
        if row is None:
            return SimpleNamespace(modified_count=0)
        row.update(update["$set"])
        for key in update.get("$unset", {}):
            row.pop(key,None)
        return SimpleNamespace(modified_count=1)

    def insert_one(self, value, session=None):
        self.rows.append(dict(value))
        return SimpleNamespace(inserted_id="synthetic")


class Storage:
    def __init__(self):
        self.verified = 0
        self.fail = False

    def verify_readback(self, evidence):
        self.verified += 1
        if self.fail:
            raise RuntimeError("S3_READBACK_FAILURE")


def harness(monkeypatch):
    row = {
        "tenant_id":TENANT, "intent_id":FAI,
        "instruction_id":FEI,"instruction_revision":1,
        "dossier_id":FAG,"dossier_revision":2,
        "principal_id":"synthetic-founder",
        "status":RUNNING,"lease_owner":"independent-worker",
        "lease_token":LEASE.token,"lease_attempt":1,
        "lease_expires_at":LEASE.expires_at,
        "source_fingerprint_sha3_512":"a"*128,
    }
    intents = Rows([row])
    events = Rows([{
        "tenant_id":TENANT,"intent_id":FAI,"revision":1,
        "event_type":"DOCUMENT_ISSUANCE_INTENT_ADMITTED",
        "instruction_id":FEI,
        "source_fingerprint_sha3_512":"a"*128,
    }])
    evidence = DraftCustodyEvidence(
        provider="aws_s3",storage_key="safe-versioned-object",
        object_version_id="version-one",
        tenant_id=TENANT,instruction_id=FEI,dossier_id=FAG,
        dossier_revision=2,content_sha3_512="b"*128,byte_length=400,
        source_template_sha3_512="c"*128,encrypted=True,
    )
    storage = Storage()
    monkeypatch.setattr(subject.agreement,"_run",lambda client,fn:fn("transaction"))
    monkeypatch.setattr(subject.issuance,"_read_source",
                        lambda *args:({"revision":2,"dossier_id":FAG},
                                      {"claim_sha3_512":"d"*128}))
    monkeypatch.setattr(subject.issuance,"_verify_intent",
                        lambda *args,**kwargs: "a"*128)
    args = dict(
        client=object(),intents=intents,events=events,storage=storage,
        tenant_id=TENANT,lease=LEASE,evidence=evidence,
        provenance_sha3_512="e"*128,expected_pdf_sha3_512="b"*128,
        template_sha3_512="c"*128,
        read_authorized_digests=lambda session, intent, dossier, identity: {
            "provenance_sha3_512":"e"*128,
            "pdf_sha3_512":"b"*128,
            "template_sha3_512":"c"*128,
        },
    )
    return intents,events,storage,args


def test_verified_draft_commit_never_becomes_signed_or_employed(monkeypatch):
    intents,events,storage,args = harness(monkeypatch)
    result=subject.finalize_verified_draft(**args)
    assert storage.verified==1
    assert result["document_custody_verified"] is True
    assert result["agreement_executed"] is False
    assert result["employee_admitted"] is False
    assert result["iam_granted"] is False
    assert intents.rows[0]["status"]==subject.VERIFIED
    assert len(events.rows)==2
    assert events.rows[1]["revision"]==2
    assert "lease_token" not in intents.rows[0]
    assert "verified_legal_name" not in str(intents.rows[0])
    assert "pdf_bytes" not in str(intents.rows[0])
    with pytest.raises(Exception):
        subject.finalize_verified_draft(**args)
    assert len(events.rows)==2


def test_provider_failure_keeps_outbox_claimed_and_no_receipt(monkeypatch):
    intents,events,storage,args = harness(monkeypatch)
    storage.fail=True
    with pytest.raises(RuntimeError,match="S3_READBACK_FAILURE"):
        subject.finalize_verified_draft(**args)
    assert intents.rows[0]["status"]==RUNNING
    assert len(events.rows)==1


@pytest.mark.parametrize("corruption",[
    "wrong_pdf","wrong_template","wrong_tenant","wrong_lease",
])
def test_source_or_lease_mismatch_denied_before_commit(monkeypatch,corruption):
    intents,events,storage,args = harness(monkeypatch)
    if corruption=="wrong_pdf":
        args["expected_pdf_sha3_512"]="0"*128
    if corruption=="wrong_template":
        args["template_sha3_512"]="0"*128
    if corruption=="wrong_tenant":
        args["tenant_id"]="FOREIGN-TENANT"
    if corruption=="wrong_lease":
        args["lease"]=IssuanceLease(FAI,"old-stale-token",LEASE.expires_at,1)
    with pytest.raises((HTTPException,ValueError)):
        subject.finalize_verified_draft(**args)
    assert intents.rows[0]["status"]==RUNNING
    assert len(events.rows)==1


def test_changed_source_refused_in_transaction_even_after_s3_readback(monkeypatch):
    intents,events,storage,args = harness(monkeypatch)
    def deny(*args,**kwargs):
        raise HTTPException(409,"HR23_ISSUANCE_SOURCE_OR_AUDIT_CHANGED")
    monkeypatch.setattr(subject.issuance,"_verify_intent",deny)
    with pytest.raises(HTTPException) as error:
        subject.finalize_verified_draft(**args)
    assert error.value.status_code==409
    assert storage.verified==1
    assert intents.rows[0]["status"]==RUNNING
    assert len(events.rows)==1


@pytest.mark.parametrize("changed",["pdf_sha3_512","template_sha3_512","provenance_sha3_512"])
def test_unauthorized_document_binding_denied_inside_transaction(monkeypatch,changed):
    intents,events,storage,args = harness(monkeypatch)
    expected = {
        "provenance_sha3_512":"e"*128,
        "pdf_sha3_512":"b"*128,
        "template_sha3_512":"c"*128,
    }
    expected[changed] = "0"*128
    args["read_authorized_digests"] = (
        lambda session, intent, dossier, identity: expected
    )
    with pytest.raises(HTTPException) as error:
        subject.finalize_verified_draft(**args)
    assert error.value.status_code == 409
    assert error.value.detail == "HR23_ISSUANCE_APPROVED_SOURCE_DIGEST_MISMATCH"
    assert intents.rows[0]["status"] == RUNNING
    assert len(events.rows) == 1

# ARTIFACT: tests/unit/test_hr23_employment_agreement_issuance_completion.py
# VERSION: v1.0.1-SOVEREIGN-AUDIT
# AUTHORITY BOUNDARY: Worker/test evidence cannot sign or admit an employee.
# TENANT POSTURE: Exact authorized tenant/source only.
# FAIL-CLOSED POSTURE: Stale source, missing custody or invalid lease denied.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
