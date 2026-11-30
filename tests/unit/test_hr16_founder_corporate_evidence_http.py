"""TITLE: WILSY OS HR16 Founder Corporate Evidence HTTP Certificate
VERSION: v1.5.0-FOUNDER-SOURCE-DECLARATION-CERT
AUTHORITY: Python EOS synthetic dependency-overridden boundary regression.
EPITOME: Prove exact Owner/Founder admission, no false director verification,
         private KMS custody, idempotency and transaction-backed immutable receipts.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr16_founder_corporate_evidence_http.py
COLLABORATION / OWNERSHIP: founder_corporate_evidence_router.
CERTIFICATION / UPDATE DATE: 2026-11-29
CHANGELOG: v1.5.0-FOUNDER-SOURCE-DECLARATION-CERT certifies Owner source-bound declaration, idempotency, immutable event, and no independent director or IAM grant.
HISTORICAL CHANGELOG: v1.4.0-INITIAL-DIRECTOR-EVIDENCE-CERT proves only exact protected CoR14.1A source fingerprint and original issue date document initial appointment, never current office or IAM.\nHISTORICAL CHANGELOG: v1.3.0-DIRECTOR-READINESS-RECONCILIATION-CERT verifies source-specific director readiness, never promoting custody or enquiry to identity evidence.\nHISTORICAL CHANGELOG: v1.3.0-FOUNDER-SELF-ACCESS-INSPECTOR-CERT adds read-only exact-tenant IAM assignment and current permission decision tests without tenant switching or granting access.
CHANGELOG: v1.5.0-FOUNDER-SOURCE-DECLARATION-CERT verifies CIPC certificate, enquiry screenshot, independently reviewed current disclosure remain separated and never create false director/identity authority.\nHISTORICAL CHANGELOG: v1.2.0-CORPORATE-INDEPENDENT-REVIEW-CERT certifies separate principal review, replay, immutable event, false current-identity claims and same-principal denial after business-role switch.
CHANGELOG: v1.1.0-PRIVATE-S3-READBACK-CERT confirms complete encrypted S3 readback before a custodied receipt and denies corrupt private object content, including after successful PUT.
CHANGELOG: v1.0.1-BOUNDED-SYNTHETIC-PDF-TEST checks bounded reads under a synthetic low size limit instead of a resource-intensive 8 MiB multipart request; failure semantics remain identical.
CHANGELOG: v1.0.0-FOUNDER-CIPC-EVIDENCE-HTTP-CERT checks scoped corporate custody and denies mistaken employment/director authority.
COMPLIANCE: AGENTS.md, POPIA section 19, GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic PDF only, no actual identity or certificate.
TENANT BOUNDARY: Strict canonical WILSY and current Founder principal.
AUTHORITY BOUNDARY: Tests override IAM only in FastAPI TestClient.
FINANCIAL AUTHORITY BOUNDARY: No compensation or payments.
"""
from __future__ import annotations
from datetime import date
from types import SimpleNamespace

from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest

from tools.eos.api import founder_corporate_evidence_router as subject

TENANT = subject.TENANT
PDF = b"%PDF-1.7\n" + b"Synthetic nonpersonal corporate test content.\n" * 12 + b"%%EOF\n"


class Rows:
    """In-memory exact-scope backing source with no production transactions."""
    def __init__(self):
        self.rows = []
    def find_one(self, query, *, session):
        return next((row for row in self.rows if all(
            (k not in row) == (not v["$exists"])
            if isinstance(v, dict) and set(v) == {"$exists"}
            else row.get(k) == v for k, v in query.items())), None)
    def insert_one(self, row, *, session):
        self.rows.append(row.copy())
        return SimpleNamespace(inserted_id="synthetic")
    def update_one(self, query, update, *, session):
        row = self.find_one(query, session=session)
        if row is None:
            return SimpleNamespace(modified_count=0)
        row.update(update["$set"])
        return SimpleNamespace(modified_count=1)
    def find(self, query, projection, *, session):
        rows = [x for x in self.rows if all(x.get(k) == v for k, v in query.items())]
        class Cursor:
            def __init__(self, values):self.values = values
            def limit(self, _):return self
            def sort(self, _):return self
            def __iter__(self):return iter(self.values)
        return Cursor(rows)


class Founders:
    """Durable designation predicate simulator."""
    def __init__(self, principal="founder-id", active=True, duplicate=False):
        self.principal = principal
        self.active = active
        self.duplicate = duplicate
    def find(self, query, projection, *, session):
        assert query == {"tenant_id": TENANT, "designation": "Founder"}
        entry = {"principal_id": self.principal, "state": "ACTIVE" if self.active else "INACTIVE",
                 "business_role": "tenant_owner", "grants_permissions": False}
        rows = [entry, entry] if self.duplicate else [entry]
        class Cursor:
            def limit(self, _):return self
            def __iter__(self):return iter(rows)
        return Cursor()


def harness(monkeypatch, tenant=TENANT, role="tenant_owner", principal="founder-id", founder=None):
    """Compose one independently synthetic authenticated EOS boundary."""
    api = FastAPI()
    api.include_router(subject.router)
    ctx = SimpleNamespace(tenant_id=tenant,
        identity=SimpleNamespace(identity_id=principal),
        decision=SimpleNamespace(business_role=role))
    api.dependency_overrides[subject._READ] = lambda:ctx
    api.dependency_overrides[subject._WRITE] = lambda:ctx
    api.dependency_overrides[subject._REVIEW] = lambda: SimpleNamespace(
        tenant_id=TENANT, identity=SimpleNamespace(identity_id="independent-checker"),
        decision=SimpleNamespace(business_role="tenant_hr_director"),
    )
    records, events = Rows(), Rows()
    stored = []
    class Storage:
        def put_object(self, **kwargs):
            stored.append(kwargs)
        def get_object(self, *, Bucket, Key):
            item = next(x for x in stored if x["Bucket"] == Bucket and x["Key"] == Key)
            class Body:
                def read(self, maximum):
                    return item["Body"][:maximum]
                def close(self):
                    pass
            return {
                "Body": Body(), "ServerSideEncryption": item["ServerSideEncryption"],
                "SSEKMSKeyId": item["SSEKMSKeyId"], "ContentLength": len(item["Body"]),
                "ContentType": item["ContentType"], "Metadata": item["Metadata"],
            }
    monkeypatch.setattr(subject,"_source",lambda:(object(),records,events,founder or Founders()))
    monkeypatch.setattr(subject,"_transaction",lambda client, fn:fn("TRANSACTION"))
    monkeypatch.setattr(subject,"_indexes",lambda records,events:None)
    monkeypatch.setattr(subject,"_s3",lambda:(Storage(),"private-bucket","synthetic-kms-key"))
    return TestClient(api),records,events,stored


def send(client, key="candidate-free-cipc-test-key-12345", data=PDF):
    return client.post("/api/hr/founder/corporate-evidence",
        headers={"Idempotency-Key":key},
        data={"document_kind":"CIPC_COR14_3","claimed_document_date":"2024-10-02"},
        files={"file":("synthetic.pdf",data,"application/pdf")})


def test_director_readiness_never_promotes_custody_or_self_supplied_enquiry(monkeypatch):
    client, records, events, _ = harness(monkeypatch)
    observations = Rows()
    monkeypatch.setattr(subject, "get_database", lambda: SimpleNamespace(
        get_collection=lambda name, **kwargs: observations,
    ))
    first = client.get("/api/hr/founder/corporate-evidence/director-verification-readiness")
    assert first.status_code == 200, first.text
    assert first.json()["status"] == "NO_VERIFIED_CIPC_CUSTODY"
    assert first.json()["next_step"] == "REGISTER_OFFICIAL_CIPC_EVIDENCE"
    assert send(client).status_code == 201
    certificate = client.get("/api/hr/founder/corporate-evidence/director-verification-readiness")
    assert certificate.status_code == 200
    assert certificate.json()["status"] == "REGISTRATION_CERTIFICATE_HELD"
    observations.rows.append({
        "tenant_id": TENANT, "principal_id": "founder-id",
        "evidence_id": "CEN-" + "B" * 32,
        "status": "CUSTODIED_PENDING_INDEPENDENT_VERIFICATION",
        "registered_at": __import__("datetime").datetime.now(__import__("datetime").timezone.utc),
    })
    enquiry = client.get("/api/hr/founder/corporate-evidence/director-verification-readiness")
    assert enquiry.status_code == 200
    assert enquiry.json()["status"] == "CIPC_ENQUIRY_HELD_NOT_INDEPENDENTLY_VERIFIED"
    assert enquiry.json()["next_step"] == "OFFICIAL_CURRENT_DISCLOSURE_REQUIRED"
    assert enquiry.json()["current_director_verified"] is False
    assert enquiry.json()["independent_identity_bound"] is False
    assert enquiry.json()["employee_admitted"] is False
    assert enquiry.json()["grants_permissions"] is False


def test_current_disclosure_readiness_requires_independent_review_and_identity(monkeypatch):
    client, records, events, _ = harness(monkeypatch)
    monkeypatch.setattr(subject, "get_database", lambda: SimpleNamespace(
        get_collection=lambda name, **kwargs: Rows(),
    ))
    from datetime import datetime, timezone
    records.rows.append({
        "tenant_id": TENANT, "principal_id": "founder-id",
        "evidence_id": "CEV-" + "C" * 32, "document_kind": "CIPC_CURRENT_DISCLOSURE",
        "status": "CUSTODIED_PENDING_VERIFICATION",
        "registered_at": datetime.now(timezone.utc),
    })
    pending = client.get("/api/hr/founder/corporate-evidence/director-verification-readiness")
    assert pending.status_code == 200
    assert pending.json()["status"] == "CURRENT_DISCLOSURE_AWAITING_INDEPENDENT_REVIEW"
    records.rows[0]["status"] = "INDEPENDENT_REVIEW_RECORDED"
    reviewed = client.get("/api/hr/founder/corporate-evidence/director-verification-readiness")
    assert reviewed.status_code == 200
    assert reviewed.json()["status"] == "DOCUMENTARY_REVIEW_RECORDED_IDENTITY_UNVERIFIED"
    assert reviewed.json()["next_step"] == "INDEPENDENT_IDENTITY_BINDING_REQUIRED"
    assert reviewed.json()["current_director_verified"] is False


def test_pinned_cor141a_initial_director_appointment_is_documented_not_current(monkeypatch):
    """Only the previously inspected CIPC email PDF fingerprint admits original-office proof."""
    from datetime import datetime, timezone
    client, records, events, _ = harness(monkeypatch)
    monkeypatch.setattr(subject, "get_database", lambda: SimpleNamespace(
        get_collection=lambda name, **kwargs: Rows(),
    ))
    # First prove generic CoR14.1A custody never becomes a verified appointment.
    uploaded = client.post("/api/hr/founder/corporate-evidence",
        headers={"Idempotency-Key": "synthetic-initial-director-test-key"},
        data={"document_kind": "CIPC_COR14_1A", "claimed_document_date": "2024-10-30"},
        files={"file": ("notice.pdf", PDF, "application/pdf")})
    assert uploaded.status_code == 201, uploaded.text
    assert uploaded.json()["record"]["original_director_appointment_documented"] is False
    receipt = client.get("/api/hr/founder/corporate-evidence/director-verification-readiness")
    assert receipt.status_code == 200
    assert receipt.json()["initial_director_appointment_documented"] is False
    # Simulate the exact independently inspected, digest-pinned document after
    # the same S3/KMS custody readback; never put actual private PDF in Git.
    records.rows[0]["sha512"] = subject._ORIGINAL_COR141A_SHA512
    verified = client.get("/api/hr/founder/corporate-evidence/director-verification-readiness")
    assert verified.status_code == 200, verified.text
    state = verified.json()
    assert state["status"] == "INITIAL_DIRECTOR_APPOINTMENT_DOCUMENTED"
    assert state["initial_director_appointment_documented"] is True
    assert state["initial_director_appointment_date"] == "2024-10-02"
    assert state["next_step"] == "CURRENT_DIRECTOR_STANDING_CONFIRMATION_REQUIRED"
    assert state["current_director_verified"] is False
    assert state["independent_identity_bound"] is False
    assert state["employee_admitted"] is False
    assert state["grants_permissions"] is False
    listing = client.get("/api/hr/founder/corporate-evidence")
    assert listing.status_code == 200
    assert listing.json()["items"][0]["original_director_appointment_documented"] is True
    # The pinned digest alone is not enough if the claimed issue date differs.
    records.rows[0]["claimed_document_date"] = "2026-10-27"
    bad_date = client.get("/api/hr/founder/corporate-evidence/director-verification-readiness")
    assert bad_date.json()["initial_director_appointment_documented"] is False
    assert len(events.rows) == 1


def test_independent_current_cipc_review_records_only_review_not_employment(monkeypatch):
    """A separate reviewer records current-document inspection without issuing identity."""
    client, records, events, stored = harness(monkeypatch)
    from datetime import datetime, timezone
    today = datetime.now(timezone.utc).date().isoformat()
    response = client.post("/api/hr/founder/corporate-evidence",
        headers={"Idempotency-Key":"synthetic-current-disclosure-2026"},
        data={"document_kind":"CIPC_CURRENT_DISCLOSURE","claimed_document_date":today},
        files={"file":("current.pdf",PDF,"application/pdf")})
    assert response.status_code==201,response.text
    evidence_id=response.json()["record"]["evidence_id"]
    review_body={
        "official_disclosure_reference":"CIPC-2026-DISCLOSURE-12345",
        "company_registration_number":"2024/617944/07",
        "observed_current_director":True,
        "review_reason":"Independently inspected the current official CIPC disclosure and confirmed matching company records.",
        "verified_issuer_channel":"CIPC_OFFICIAL_DISCLOSURE_PORTAL",
        "expected_record_status":"CUSTODIED_PENDING_VERIFICATION",
    }
    result=client.post(
        f"/api/hr/founder/corporate-evidence/{evidence_id}/independent-review",
        headers={"Idempotency-Key":"different-checker-review-2026"},
        json=review_body)
    assert result.status_code==200,result.text
    assert result.json()["record"]["status"]=="INDEPENDENT_REVIEW_RECORDED"
    assert result.json()["record"]["current_director_verified"] is False
    assert result.json()["current_director_verified"] is False
    assert result.json()["record"]["independent_review_recorded"] is True
    assert events.rows[-1]["checker_principal_id"]=="independent-checker"
    assert events.rows[-1]["maker_principal_id"]=="founder-id"
    replay=client.post(
        f"/api/hr/founder/corporate-evidence/{evidence_id}/independent-review",
        headers={"Idempotency-Key":"different-checker-review-2026"},json=review_body)
    assert replay.status_code==200 and replay.json()["replayed"] is True
    altered={**review_body,"review_reason":review_body["review_reason"]+" altered"}
    conflicting=client.post(
        f"/api/hr/founder/corporate-evidence/{evidence_id}/independent-review",
        headers={"Idempotency-Key":"different-checker-review-2026"},json=altered)
    assert conflicting.status_code==409
    assert len(events.rows)==2


def test_founder_cannot_independently_review_own_corporate_evidence(monkeypatch):
    """Switching capacity never makes the same principal an independent checker."""
    client,records,events,stored=harness(monkeypatch)
    response=send(client)
    assert response.status_code==201
    evidence=response.json()["record"]["evidence_id"]
    client.app.dependency_overrides[subject._REVIEW]=lambda:SimpleNamespace(
        tenant_id=TENANT,identity=SimpleNamespace(identity_id="founder-id"),
        decision=SimpleNamespace(business_role="tenant_hr_director"))
    review={
        "official_disclosure_reference":"CIPC-2026-DISCLOSURE-12345",
        "company_registration_number":"2024/617944/07",
        "observed_current_director":True,
        "review_reason":"Synthetic evidence cannot certify current director or identity status independently.",
        "verified_issuer_channel":"CIPC_OFFICIAL_DISCLOSURE_PORTAL",
        "expected_record_status":"CUSTODIED_PENDING_VERIFICATION",
    }
    result=client.post(f"/api/hr/founder/corporate-evidence/{evidence}/independent-review",
        headers={"Idempotency-Key":"founder-self-review-test"},json=review)
    assert result.status_code==403
    assert result.json()["detail"]=="CORPORATE_INDEPENDENT_REVIEW_REQUIRED"
    assert len(events.rows)==1


def test_owner_receipt_has_private_sse_kms_custody_and_no_director_claim(monkeypatch):
    """Only verified private binary custody yields the public unverified receipt."""
    client,records,events,stored=harness(monkeypatch)
    response=send(client)
    assert response.status_code==201,response.text
    body=response.json()
    assert body["record"]["status"]=="CUSTODIED_PENDING_VERIFICATION"
    assert body["record"]["current_director_verified"] is False
    assert body["record"]["linked_to_existing_principal"] is True
    assert "object_key" not in response.text and "sha512" not in response.text
    assert "founder-id" not in response.text
    assert stored[0]["ServerSideEncryption"]=="aws:kms"
    assert stored[0]["Body"]==PDF
    assert len(events.rows)==1
    listed=client.get("/api/hr/founder/corporate-evidence")
    assert listed.status_code==200
    assert listed.json()["current_director_verified"] is False
    assert listed.json()["items"][0]["status"]=="CUSTODIED_PENDING_VERIFICATION"


def test_replay_is_idempotent_and_conflicting_bytes_fail(monkeypatch):
    """Retrying same document never creates a second immutable corporate receipt."""
    client,records,events,stored=harness(monkeypatch)
    assert send(client).status_code==201
    repeated=send(client)
    assert repeated.status_code==201
    assert repeated.json()["replayed"] is True
    assert len(records.rows)==len(events.rows)==len(stored)==1
    wrong=send(client,data=PDF.replace(b"test content",b"other dataxx"))
    assert wrong.status_code==409
    assert wrong.json()["detail"]=="CORPORATE_EVIDENCE_REPLAY_CONFLICT"


@pytest.mark.parametrize("tenant,role,principal,founder",[
    ("PAYING-TENANT","tenant_owner","founder-id",None),
    (TENANT,"tenant_hr_director","founder-id",None),
    (TENANT,"tenant_owner","other-principal",None),
    (TENANT,"tenant_owner","founder-id",Founders(active=False)),
    (TENANT,"tenant_owner","founder-id",Founders(duplicate=True)),
])
def test_wrong_scope_identity_or_inactive_founder_denied(monkeypatch,tenant,role,principal,founder):
    """Other tenants, HR capacities and unverified Founders cannot view or write."""
    client,records,events,stored=harness(monkeypatch,tenant=tenant,role=role,
                                          principal=principal,founder=founder)
    assert client.get("/api/hr/founder/corporate-evidence").status_code==403
    assert send(client).status_code==403
    assert records.rows==[] and events.rows==[] and stored==[]


@pytest.mark.parametrize("file_content",[
    b"not a PDF",
    b"%PDF-1.7\n" + b"x"*200,

])
def test_malformed_or_oversized_pdf_does_not_reach_private_storage(monkeypatch,file_content):
    """Reject bad PDF before provider, Mongo or identity evidence mutation."""
    client,records,events,stored=harness(monkeypatch)
    result=send(client,data=file_content)
    assert result.status_code==422
    assert records.rows==[] and events.rows==[] and stored==[]


def test_bound_is_enforced_before_storage_with_small_simulated_limit(monkeypatch):
    """A reduced synthetic limit certifies bounded reads without uploading 8 MiB to CI."""
    client, records, events, stored = harness(monkeypatch)
    monkeypatch.setattr(subject, "MAX_PDF_BYTES", 128)
    document = b"%PDF-1.7\\n" + b"x" * 180 + b"%%EOF"
    result = send(client, data=document)
    assert result.status_code == 422
    assert records.rows == [] and events.rows == [] and stored == []


def test_provider_readback_mismatch_does_not_commit_custody(monkeypatch):
    """A successful S3 PUT but corrupt GET must remain an incomplete intent."""
    client,records,events,stored=harness(monkeypatch)
    class Corrupt:
        def put_object(self, **kwargs):
            stored.append(kwargs)
        def get_object(self, **kwargs):
            class Body:
                def read(self, maximum):
                    return b"%PDF-1.7\\nCORRUPTED"
                def close(self):
                    pass
            return {"Body":Body(),"ServerSideEncryption":"aws:kms",
                    "SSEKMSKeyId":"synthetic-kms-key",
                    "ContentLength":len(PDF),"ContentType":"application/pdf",
                    "Metadata":{"sha512":"unverified","evidence-id":"wrong"}}
    monkeypatch.setattr(subject,"_s3",lambda:(Corrupt(),"private-bucket","synthetic-kms-key"))
    result=send(client)
    assert result.status_code==503
    assert result.json()["detail"]=="CORPORATE_EVIDENCE_PROVIDER_READBACK_INVALID"
    assert len(records.rows)==1 and records.rows[0]["status"]=="UPLOAD_PENDING"
    assert events.rows==[]


def test_storage_failure_never_claims_custodied(monkeypatch):
    """A failed upload retains only incomplete ledger truth; no verification claim."""
    client,records,events,stored=harness(monkeypatch)
    class Outage:
        def put_object(self,**kwargs):
            raise subject.ClientError({"Error":{"Code":"AccessDenied","Message":"synthetic"}},"PutObject")
    monkeypatch.setattr(subject,"_s3",lambda:(Outage(),"private-bucket","synthetic-key"))
    result=send(client)
    assert result.status_code==503
    assert records.rows[0]["status"]=="UPLOAD_PENDING"
    assert events.rows==[]




def test_founder_self_access_inspector_shows_current_assignment_and_permission_decisions(monkeypatch):
    """Read-only current-truth inspection never creates grants or CIPC verification."""
    from tools.eos.auth.role_assignment import RoleAssignmentStatus
    from tools.eos.auth.tenant_authorization import (
        TenantAuthorizationDecision, TenantAuthorizationReason,
    )
    seen = []
    class AssignmentRepo:
        def resolve(self, principal, tenant, role, *, session=None):
            seen.append(("assignment", principal, tenant, role))
            return SimpleNamespace(status=RoleAssignmentStatus.ACTIVE, revision=9)
    def decision(**kwargs):
        seen.append(("decision", kwargs["principal_id"], kwargs["tenant_id"], kwargs["operation"]))
        return TenantAuthorizationDecision(
            True, TenantAuthorizationReason.AUTHORIZED, "tenant_owner", "TENANT_OWNER",
        )
    monkeypatch.setattr(subject, "authorize_tenant_operation", decision)
    ctx=SimpleNamespace(
        tenant_id=TENANT,
        identity=SimpleNamespace(identity_id="founder-id",principal_scope="GLOBAL",roles=("tenant_owner",)),
        decision=SimpleNamespace(business_role="tenant_owner"),
    )
    result=subject.inspect_own_corporate_evidence_authority(
        context=ctx,principal_repository=object(),membership_repository=object(),
        role_repository=AssignmentRepo(),
    )
    assert result["schema"]=="WILSY-FOUNDER-SELF-ACCESS-INSPECTION/V1"
    assert result["assignment_status"]=="ACTIVE"
    assert result["assignment_revision"]==9
    assert result["selected_capacity"]=="tenant_owner"
    assert result["read_only"] is True and result["grants_permissions"] is False
    assert result["current_director_verified"] is False
    assert len(result["permissions"])==2
    assert all(item["allowed"] and item["reason_code"]=="AUTHORIZED" for item in result["permissions"])
    assert seen[0]==("assignment","founder-id",TENANT,"TENANT_OWNER")
    assert len(seen)==3


def test_founder_self_access_inspection_does_not_infer_missing_role_or_denied_permission(monkeypatch):
    from tools.eos.auth.role_assignment_repository import RoleAssignmentNotFoundError
    from tools.eos.auth.tenant_authorization import (
        TenantAuthorizationDecision, TenantAuthorizationReason,
    )
    class Missing:
        def resolve(self, *args):
            raise RoleAssignmentNotFoundError("ROLE_ASSIGNMENT_NOT_FOUND")
    monkeypatch.setattr(subject,"authorize_tenant_operation",lambda **_:
        TenantAuthorizationDecision(False,TenantAuthorizationReason.PERMISSION_NOT_GRANTED,"tenant_owner"))
    ctx=SimpleNamespace(tenant_id=TENANT,
        identity=SimpleNamespace(identity_id="founder-id",principal_scope="GLOBAL",roles=("tenant_owner",)),
        decision=SimpleNamespace(business_role="tenant_owner"))
    result=subject.inspect_own_corporate_evidence_authority(
        context=ctx,principal_repository=object(),membership_repository=object(),
        role_repository=Missing(),
    )
    assert result["assignment_status"]=="NOT_ASSIGNED"
    assert all(not item["allowed"] for item in result["permissions"])
    assert all(item["reason_code"]=="PERMISSION_NOT_GRANTED" for item in result["permissions"])
    assert result["policy_declares_corporate_read"] is True


@pytest.mark.parametrize("tenant,role,principal_scope,roles",[
    ("CUSTOMER-TENANT","tenant_owner","GLOBAL",("tenant_owner",)),
    (TENANT,"tenant_hr_director","GLOBAL",("tenant_hr_director",)),
    (TENANT,"tenant_owner","GLOBAL",("tenant_owner","tenant_hr_director")),
    (TENANT,"tenant_owner","SYSTEM",("tenant_owner",)),
])
def test_founder_self_access_inspection_denies_foreign_or_ineligible_context(
    tenant,role,principal_scope,roles,
):
    from fastapi import HTTPException
    ctx=SimpleNamespace(tenant_id=tenant,
        identity=SimpleNamespace(identity_id="founder-id",principal_scope=principal_scope,roles=roles),
        decision=SimpleNamespace(business_role=role))
    with pytest.raises(HTTPException) as exc:
        subject.inspect_own_corporate_evidence_authority(
            context=ctx,principal_repository=object(),membership_repository=object(),
            role_repository=object(),
        )
    assert exc.value.status_code==403



def test_solo_founder_declaration_is_source_bound_idempotent_and_not_independent(monkeypatch):
    """Owner can attest to protected recent CIPC source without inventing a checker."""
    from datetime import datetime, timezone
    client, records, events, _ = harness(monkeypatch)
    monkeypatch.setattr(subject, "get_database", lambda: SimpleNamespace(
        get_collection=lambda name, **kwargs: Rows(),
    ))
    evidence_id = "CEV-" + "D" * 32
    records.rows.append({
        "tenant_id": TENANT, "principal_id": "founder-id",
        "evidence_id": evidence_id, "document_kind": "CIPC_CURRENT_DISCLOSURE",
        "claimed_document_date": datetime.now(timezone.utc).date().isoformat(),
        "sha512": "a" * 128, "status": "CUSTODIED_PENDING_VERIFICATION",
        "registered_at": datetime.now(timezone.utc),
    })
    payload = {
        "observed_current_director": True,
        "acknowledged_personal_declaration": True,
        "statement": "I inspected the retained official current CIPC disclosure and confirm it identifies me as the currently listed company director.",
        "expected_record_status": "CUSTODIED_PENDING_VERIFICATION",
    }
    uri = f"/api/hr/founder/corporate-evidence/{evidence_id}/founder-declaration"
    headers = {"Idempotency-Key": "founder-director-declaration-2026-11-30"}
    result = client.post(uri, json=payload, headers=headers)
    assert result.status_code == 201, result.text
    body = result.json()
    assert body["record"]["founder_declaration_recorded"] is True
    assert body["record"]["status"] == "CUSTODIED_PENDING_VERIFICATION"
    assert body["current_director_verified"] is False
    assert body["independent_identity_bound"] is False
    assert body["employee_admitted"] is False and body["grants_permissions"] is False
    assert len(events.rows) == 1
    assert events.rows[0]["event_type"] == "FOUNDER_DIRECTOR_SOURCE_DECLARATION_RECORDED"
    assert events.rows[0]["principal_id"] == "founder-id"
    assert events.rows[0]["independent_cipc_confirmation"] is False
    assert events.rows[0]["source_sha512"] == "a" * 128
    listed = client.get("/api/hr/founder/corporate-evidence")
    assert listed.status_code == 200
    assert listed.json()["items"][0]["founder_declaration_recorded"] is True
    state = client.get("/api/hr/founder/corporate-evidence/director-verification-readiness")
    assert state.status_code == 200
    assert state.json()["status"] == "FOUNDER_DIRECTOR_DECLARATION_RECORDED"
    assert state.json()["founder_declaration_recorded"] is True
    assert state.json()["current_director_verified"] is False
    replay = client.post(uri, json=payload, headers=headers)
    assert replay.status_code == 201 and replay.json()["replayed"] is True
    assert len(events.rows) == 1
    conflict = client.post(uri, json={**payload, "statement": payload["statement"] + " Verified."}, headers=headers)
    assert conflict.status_code == 409
    assert len(events.rows) == 1


def test_founder_declaration_requires_current_held_official_source_and_exact_owner(monkeypatch):
    """Attestation never upgrades an absent/stale source or a different role."""
    from datetime import datetime, timezone
    client, records, _, _ = harness(monkeypatch)
    evidence_id = "CEV-" + "E" * 32
    path = f"/api/hr/founder/corporate-evidence/{evidence_id}/founder-declaration"
    payload = {
        "observed_current_director": True,
        "acknowledged_personal_declaration": True,
        "statement": "I inspected the current official register directly and confirm the exact director information it contains.",
        "expected_record_status": "CUSTODIED_PENDING_VERIFICATION",
    }
    headers = {"Idempotency-Key": "founder-director-declaration-test-key"}
    assert client.post(path, json=payload, headers=headers).status_code == 404
    records.rows.append({
        "tenant_id": TENANT, "principal_id": "founder-id",
        "evidence_id": evidence_id, "document_kind": "CIPC_COR14_1A",
        "claimed_document_date": datetime.now(timezone.utc).date().isoformat(),
        "sha512": "b" * 128, "status": "CUSTODIED_PENDING_VERIFICATION",
        "registered_at": datetime.now(timezone.utc),
    })
    assert client.post(path, json=payload, headers=headers).status_code == 409
    records.rows[0]["document_kind"] = "CIPC_CURRENT_DISCLOSURE"
    records.rows[0]["claimed_document_date"] = "2024-10-30"
    assert client.post(path, json=payload, headers=headers).status_code == 409
    records.rows[0]["claimed_document_date"] = datetime.now(timezone.utc).date().isoformat()
    assert client.post(path, json={**payload, "acknowledged_personal_declaration": False}, headers=headers).status_code == 422
    other, other_rows, _, _ = harness(monkeypatch, role="tenant_hr_director")
    other_rows.rows.append(records.rows[0].copy())
    assert other.post(path, json=payload, headers=headers).status_code == 403

# ARTIFACT: tests/unit/test_hr16_founder_corporate_evidence_http.py
# VERSION: v1.5.0-FOUNDER-SOURCE-DECLARATION-CERT
# AUTHORITY BOUNDARY: Synthetic IAM only, never certificate attestation.
# TENANT POSTURE: Foreign tenants and principal mismatch denied.
# FAIL-CLOSED POSTURE: Invalid PDF and failed KMS provider do not create custodied truth.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
