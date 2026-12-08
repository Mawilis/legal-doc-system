"""TITLE: WILSY HR19 Candidate Interview Consent HTTP Authority Tests.
VERSION: v1.1.0-HR19-INVITATION-READINESS-BOUNDARY
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Certify candidate-only opt-in, source-bound enrollment, current
    invitation inbox and verified-delivery RSVP without HR impersonation.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr19_candidate_consent_portal_http.py
COLLABORATION / OWNERSHIP: tools.eos.api.candidate_offer_portal_router,
    canonical interview consent and invitation registries.
CERTIFICATION / UPDATE DATE: 2026-12-08.
CHANGELOG: v1.1.0-HR19-INVITATION-READINESS-BOUNDARY proves the HR read-only invitation prerequisite projection stays blocked without candidate opt-in and independent enrollment, and returns READY only with both source facts.
CHANGELOG: v1.1.0-HR19-INVITATION-READINESS-BOUNDARY adds synthetic
    authenticated-boundary and exact-source operation checks; external
    provider delivery is not simulated as real certification.
COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
SECURITY / PRIVACY POSTURE: Synthetic principal and candidate only.
TENANT BOUNDARY: Exact tenant/candidate references and no foreign lookup.
AUTHORITY BOUNDARY: No fabricated HR candidate consent or provider receipt.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from __future__ import annotations

from types import SimpleNamespace

from fastapi import HTTPException
from pydantic import ValidationError
import pytest

from tools.eos.api import candidate_offer_portal_router as route


TENANT = "tenant-A"
CANDIDATE = "CND-TEST"
IDENTITY = SimpleNamespace(
    tenant_id=TENANT, identity_id="candidate-principal",
    roles=["CANDIDATE"], workspace_id="CANDIDATE_PORTAL",
)


class FakeCollection:
    """Support exact source queries without opening a real database."""

    def __init__(self, rows=None):
        self.rows = list(rows or [])

    def find_one(self, query, **kwargs):
        """Return only exact tenant and candidate scoped records."""
        for row in self.rows:
            if all(row.get(k) == v for k, v in query.items()
                   if not isinstance(v, dict)):
                return row
        return None

    def find(self, query, *args, **kwargs):
        """Return only synthetic exact source rows."""
        rows = [row for row in self.rows
                if all(row.get(k) == v for k, v in query.items()
                       if not isinstance(v, dict))]
        return FakeCursor(rows)


class FakeCursor:
    """Preserve chained source query operations for isolated boundary tests."""

    def __init__(self, rows):
        self.rows = rows

    def sort(self, *args):
        return self

    def limit(self, count):
        self.rows = self.rows[:count]
        return self

    def __iter__(self):
        return iter(self.rows)


class FakeDB(dict):
    """Provide canonical named collections with no external writes."""

    def __getitem__(self, key):
        if key not in self:
            self[key] = FakeCollection()
        return dict.__getitem__(self, key)


def _admitted(monkeypatch, db):
    """Inject synthetic externally authenticated exact candidate authority."""
    monkeypatch.setattr(route, "_candidate_portal_transaction",
                        lambda operation: operation(db, object()))

    def candidate_gate(*, db, tenant_id, candidate_id, identity, session):
        assert tenant_id == TENANT
        assert candidate_id == CANDIDATE
        assert identity.identity_id == IDENTITY.identity_id
        assert session is not None
        return {
            "tenant_id": TENANT, "candidate_id": CANDIDATE,
            "authenticated_candidate_principal_id": IDENTITY.identity_id,
            "subject_binding_sha3_512": "a" * 128,
        }

    monkeypatch.setattr(route, "_candidate_interview_consent_admission",
                        candidate_gate)


def test_candidate_consent_command_rejects_foreign_authority_fields():
    """Extra actor/tenant/subject fields cannot be smuggled into POST body."""
    with pytest.raises(ValidationError):
        route.CandidateInterviewContactConsentCommand(
            consent=True, expected_revision=None, principal_id="HR-OWNER",
        )
    with pytest.raises(ValidationError):
        route.CandidateInterviewContactConsentCommand(
            consent="yes", expected_revision=0,
        )
    assert route.CandidateInterviewContactConsentCommand(
        consent=True,
    ).expected_revision is None


def test_candidate_admission_rejects_mismatched_tenant_without_database_read():
    """Identity tenant mismatch denies prior to candidate source read."""
    with pytest.raises(HTTPException) as err:
        route._candidate_interview_consent_admission(
            db=FakeDB(), tenant_id="tenant-B", candidate_id=CANDIDATE,
            identity=IDENTITY, session=object(),
        )
    assert err.value.status_code == 403


def test_candidate_admission_requires_current_enrollment_and_canonical_issuer(monkeypatch):
    """No candidate enrollment means no opt-in and no HR proxy fallback."""
    class Hiring:
        def __init__(self, *args):
            pass

        def get_candidate(self, *, tenant_id, candidate_id, session):
            assert tenant_id == TENANT and candidate_id == CANDIDATE
            return SimpleNamespace(candidate_id=CANDIDATE)

    monkeypatch.setattr(route, "HiringLifecycleRegistry", Hiring)
    with pytest.raises(HTTPException) as err:
        route._candidate_interview_consent_admission(
            db=FakeDB(),tenant_id=TENANT,candidate_id=CANDIDATE,
            identity=IDENTITY,session=object(),
        )
    assert err.value.status_code == 403

    enrollment={
        "tenant_id":TENANT,"candidate_id":CANDIDATE,
        "principal_id":IDENTITY.identity_id,"role":"CANDIDATE",
        "state":"ACTIVE","revoked_at":None,"approval_state":"APPROVED",
        "subject_binding_sha3_512":"a"*128,
    }
    db=FakeDB({route.CandidatePortalSessionAdmission.COLLECTION:
               FakeCollection([enrollment])})
    calls=[]

    class Admission:
        COLLECTION=route.CandidatePortalSessionAdmission.COLLECTION

        def __init__(self, records):
            assert records is db[self.COLLECTION]

        def authorize(self, **kwargs):
            calls.append(kwargs)
            assert kwargs["expected_subject_binding_sha3_512"]=="a"*128
            assert kwargs["identity"] is IDENTITY
            return {"authenticated_candidate_principal_id":IDENTITY.identity_id,
                    "subject_binding_sha3_512":"a"*128}

    monkeypatch.setattr(route,"CandidatePortalSessionAdmission",Admission)
    result=route._candidate_interview_consent_admission(
        db=db,tenant_id=TENANT,candidate_id=CANDIDATE,
        identity=IDENTITY,session=object(),
    )
    assert result["authenticated_candidate_principal_id"]==IDENTITY.identity_id
    assert len(calls)==1


def test_canonical_contact_consent_read_and_opt_in_receipt_are_identity_bound(monkeypatch):
    """Only actual source readback follows the candidate-authored command."""
    db=FakeDB()
    _admitted(monkeypatch,db)
    commands=[]
    stored={"candidate_id":CANDIDATE,"status":"OPTED_IN",
            "revision":1,"consent_reference":"ICS-TEST",
            "recorded_at":"2026-12-08T09:00:00+00:00"}

    class Registry:
        def __init__(self, records, events):
            assert records is db[route.INTERVIEW_CONTACT_CONSENTS]

        @staticmethod
        def ensure_indexes(*args):
            pass

        def get(self, *, tenant_id, candidate_id, session):
            assert tenant_id==TENANT and candidate_id==CANDIDATE
            return stored

        def record(self, **kwargs):
            commands.append(kwargs)
            assert kwargs["principal_id"]==IDENTITY.identity_id
            assert kwargs["source_subject_sha3_512"]=="a"*128
            return stored

    monkeypatch.setattr(route,"InterviewContactConsentRegistry",Registry)
    # The POST uses an explicit Mongo session instead of the generic operation helper.
    class FakeSession:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return None

        def with_transaction(self, operation, **kwargs):
            return operation(object())

    class FakeClient:
        def start_session(self):
            return FakeSession()

    monkeypatch.setattr(route,"get_database",lambda:db)
    monkeypatch.setattr(route,"get_client",lambda:FakeClient())
    body=route.CandidateInterviewContactConsentCommand(consent=True)
    receipt=route.decide_candidate_interview_contact_consent(
        candidate_id=CANDIDATE,body=body,idempotency_key="optin-1",
        tenant_id=TENANT,identity=IDENTITY,
    )
    assert receipt["status"]=="OPTED_IN"
    assert receipt["revision"]==1
    assert "source_subject_sha3_512" not in receipt
    assert len(commands)==1
    assert commands[0]["idempotency_key"]=="optin-1"
    assert commands[0]["expected_revision"] is None
    read=route.read_candidate_interview_contact_consent(
        candidate_id=CANDIDATE,tenant_id=TENANT,identity=IDENTITY,
    )
    assert read==receipt


def test_candidate_rsvp_rejects_unverified_delivery(monkeypatch):
    """QUEUED never creates CANDIDATE_CONFIRMED or candidate RSVP evidence."""
    db=FakeDB()
    _admitted(monkeypatch,db)
    inv={"tenant_id":TENANT,"candidate_id":CANDIDATE,
         "interview_id":"IVS-TEST","interview_revision":2,
         "status":"QUEUED","revision":1}
    writes=[]

    class InvitationOutbox:
        def __init__(self, *args):
            pass

        def get(self, **kwargs):
            assert kwargs["tenant_id"]==TENANT
            return inv

        def record_receipt(self, **kwargs):
            writes.append(kwargs)
            return {"status":"CANDIDATE_CONFIRMED","revision":2}

    class Sessions:
        def __init__(self, *args):
            pass

        def get(self, **kwargs):
            return {"tenant_id":TENANT,"candidate_id":CANDIDATE,
                    "revision":2}

    monkeypatch.setattr(route,"InterviewInvitationOutbox",InvitationOutbox)
    monkeypatch.setattr(route,"InterviewSessionRegistry",Sessions)
    body=route.CandidateInterviewResponseCommand(
        expected_invitation_revision=1,confirmed=True,
    )
    with pytest.raises(HTTPException) as err:
        route.respond_to_my_interview_invitation(
            candidate_id=CANDIDATE,invitation_id="IVI-TEST",
            body=body,idempotency_key="rsvp1",
            tenant_id=TENANT,identity=IDENTITY,
        )
    assert err.value.status_code==409
    assert err.value.detail=="HR19_INVITATION_DELIVERY_NOT_VERIFIED"
    assert not writes
    inv["status"]="RECIPIENT_DELIVERED"
    result=route.respond_to_my_interview_invitation(
        candidate_id=CANDIDATE,invitation_id="IVI-TEST",
        body=body,idempotency_key="rsvp1",tenant_id=TENANT,identity=IDENTITY,
    )
    assert result["status"]=="CANDIDATE_CONFIRMED"
    assert len(writes)==1
    assert writes[0]["verified_source"]=="VERIFIED_CANDIDATE_PORTAL"
    assert writes[0]["verified_actor_reference"]==IDENTITY.identity_id



def test_hr_invitation_readiness_requires_candidate_optin_and_approved_enrollment(monkeypatch):
    """Read-only HR projection cannot convert a scheduled appointment into consent."""
    import asyncio
    from tools.eos.api import interview_session_router as interviews

    interview_id="IVS-" + "A" * 32
    context=SimpleNamespace(tenant_id=TENANT,
                            identity=SimpleNamespace(identity_id="manager-A"))
    source={
        "tenant_id":TENANT,"candidate_id":CANDIDATE,
        "interview_id":interview_id,"revision":2,"status":"SCHEDULED",
        "candidate_revision":3,"requisition_id":"REQ-A",
    }
    class Sessions:
        def get(self, *, tenant_id, interview_id, session):
            assert tenant_id==TENANT and interview_id==source["interview_id"]
            return source

    db=FakeDB()
    monkeypatch.setattr(interviews,"_source_transaction",
                        lambda operation,*,mutate:operation(
                            Sessions(),object(),object(),object()))
    monkeypatch.setattr(interviews,"_admit_candidate",
                        lambda **kwargs: None)
    monkeypatch.setattr(interviews,"get_database",lambda:db)
    current={"row":None}

    class Consents:
        def __init__(self, *args):
            pass

        def get(self, **kwargs):
            assert kwargs["tenant_id"]==TENANT
            assert kwargs["candidate_id"]==CANDIDATE
            return current["row"]

    monkeypatch.setattr(interviews,"InterviewContactConsentRegistry",Consents)
    result=asyncio.run(interviews.read_interview_invitation_readiness(
        candidate_id=CANDIDATE,interview_id=interview_id,context=context,
    ))
    assert result["status"]=="CANDIDATE_CONSENT_REQUIRED"
    assert result["can_queue"] is False

    current["row"]={
        "status":"OPTED_IN","principal_id":"candidate-principal",
        "source_subject_sha3_512":"a"*128,
    }
    result=asyncio.run(interviews.read_interview_invitation_readiness(
        candidate_id=CANDIDATE,interview_id=interview_id,context=context,
    ))
    assert result["status"]=="CANDIDATE_ENROLLMENT_REQUIRED"
    assert result["can_queue"] is False

    db[interviews.CandidatePortalSessionAdmission.COLLECTION]=FakeCollection([{
        "tenant_id":TENANT,"candidate_id":CANDIDATE,
        "principal_id":"candidate-principal","role":"CANDIDATE",
        "state":"ACTIVE","revoked_at":None,"approval_state":"APPROVED",
        "subject_binding_sha3_512":"a"*128,
        "approved_by_principal_id":"independent-reviewer",
        "enrolled_by_principal_id":"enrolling-issuer",
        "valid_from":None,"valid_until":None,
    }])
    result=asyncio.run(interviews.read_interview_invitation_readiness(
        candidate_id=CANDIDATE,interview_id=interview_id,context=context,
    ))
    assert result["status"]=="READY"
    assert result["can_queue"] is True
    assert result["interview_revision"]==2

# ARTIFACT: tests/unit/test_hr19_candidate_consent_portal_http.py
# VERSION: v1.1.0-HR19-INVITATION-READINESS-BOUNDARY
# AUTHORITY BOUNDARY: Candidate session and independently approved enrollment; no HR fallback.
# TENANT POSTURE: Exact candidate, interview and invitation source boundaries.
# FAIL-CLOSED POSTURE: Never infer receipt, contact consent or employment.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
