"""TITLE: WILSY HR19 Candidate Consent and Invitation Authority Tests.
VERSION: v2.0.3-STALE-IDENTITY-BINDING-CERT
 * CHANGELOG: v2.0.3-STALE-IDENTITY-BINDING-CERT Covers rejection of an enrollment whose subject binding no longer matches the current applicant profile.
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Certify existing sovereign candidate interview portal routes against
    exact identity, consent, enrollment and delivered-only RSVP boundaries.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr19_candidate_consent_portal_http.py
COLLABORATION / OWNERSHIP: tools.eos.api.interview_candidate_portal_router;
    canonical interview consent, invitation and candidate enrollment registries.
CERTIFICATION / UPDATE DATE: 2026-12-08.
CHANGELOG: v2.0.2-HR19-MOCK-CALL-SIGNATURE-REPAIR supplies exact canonical consent collection handles for read-only HR readiness without masking missing consent.
CHANGELOG: v2.0.2-HR19-MOCK-CALL-SIGNATURE-REPAIR replaces overlapping
    offer-portal assertions with tests of the already-mounted interview
    candidate portal's canonical consent/RSVP implementation.
COMPLIANCE: AGENTS.md; POPIA section 19.
SECURITY / PRIVACY POSTURE: Synthetic candidate identity, no external email.
TENANT BOUNDARY: Exact principal, candidate and tenant.
AUTHORITY BOUNDARY: No HR or Owner consent fallback; no fabricated delivery.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from __future__ import annotations

import asyncio
from types import SimpleNamespace

from fastapi import HTTPException
from pydantic import ValidationError
import pytest

from tools.eos.api import interview_candidate_portal_router as route
from tools.eos.api import interview_session_router as hr

TENANT = "tenant-A"
CANDIDATE = "CND-A"
ACTOR = SimpleNamespace(
    identity_id="candidate-A",tenant_id=TENANT,
    roles=["CANDIDATE"],workspace_id="CANDIDATE_PORTAL",
)


def _execute(monkeypatch, db, lifecycle=None, consents=None):
    """Replace transaction plumbing only, never the action's business rules."""
    monkeypatch.setattr(route,"_transaction",
        lambda callback, *, mutate: callback(db,lifecycle,consents,object()))


def test_candidate_consent_body_rejects_actor_identity_and_nonstrict_fields():
    """Candidate principal and subject can never arrive from browser body."""
    assert route.ConsentCommand(consent=True).expected_revision is None
    with pytest.raises(ValidationError):
        route.ConsentCommand(consent="yes")
    with pytest.raises(ValidationError):
        route.ConsentCommand(consent=True,principal_id="OWNER")
    with pytest.raises(ValidationError):
        route.ConsentCommand(consent=True,expected_revision=0)


def test_exact_candidate_identity_denies_foreign_tenant_before_source_read():
    """Never reveal a candidate from a different tenant."""
    with pytest.raises(HTTPException) as captured:
        route._candidate_identity(
            db={},lifecycle=None,tenant="tenant-B",
            candidate_id=CANDIDATE,identity=ACTOR,tx=object(),
        )
    assert captured.value.status_code == 403


def test_candidate_consent_requires_authenticated_enrollment(monkeypatch):
    """Unenrolled candidate cannot create an opt-in record."""
    monkeypatch.setattr(route, "candidate_subject_binding", lambda **kwargs: "a" * 128)
    class Lifecycle:
        def get_candidate(self,**kwargs):
            assert kwargs["tenant_id"]==TENANT
            return SimpleNamespace(candidate_id=CANDIDATE,
                                   candidate_profile_reference="profile://current")

    class Enrollments:
        def find_one(self,*args,**kwargs):
            return None

    db={route.CandidatePortalSessionAdmission.COLLECTION:Enrollments()}
    with pytest.raises(HTTPException) as captured:
        route._candidate_identity(
            db=db,lifecycle=Lifecycle(),tenant=TENANT,
            candidate_id=CANDIDATE,identity=ACTOR,tx=object(),
        )
    assert captured.value.status_code==403


def test_candidate_authored_optin_uses_exact_subject_and_command_identity(monkeypatch):
    """EOS records consent with enrolled candidate principal and idempotency."""
    calls=[]
    monkeypatch.setattr(route,"_candidate_identity",lambda **kwargs:"a"*128)

    class Consent:
        def record(self,**kwargs):
            calls.append(kwargs)
            return {"tenant_id":TENANT,"candidate_id":CANDIDATE,
                    "status":"OPTED_IN","revision":1}

    _execute(monkeypatch,{},object(),Consent())
    response=asyncio.run(route.record_interview_contact_consent(
        candidate_id=CANDIDATE,body=route.ConsentCommand(consent=True),
        idempotency_key="candidate-optin-1",tenant_id=TENANT,identity=ACTOR,
    ))
    assert response["status"]=="OPTED_IN"
    assert calls[0]["principal_id"]==ACTOR.identity_id
    assert calls[0]["source_subject_sha3_512"]=="a"*128
    assert calls[0]["expected_revision"] is None
    assert calls[0]["idempotency_key"]=="candidate-optin-1"


def test_candidate_readback_cannot_claim_unrecorded_consent(monkeypatch):
    """Consent absent in EOS remains NOT_GRANTED, never implicit opt-in."""
    monkeypatch.setattr(route,"_candidate_identity",lambda **kwargs:"a"*128)

    class Consent:
        def get(self,**kwargs):
            assert kwargs["tenant_id"]==TENANT
            return None

    _execute(monkeypatch,{},object(),Consent())
    response=asyncio.run(route.read_interview_contact_consent(
        candidate_id=CANDIDATE,tenant_id=TENANT,identity=ACTOR,
    ))
    assert response["status"]=="NOT_GRANTED"
    assert response["revision"] is None


def test_candidate_rsvp_rejects_queued_before_delivery(monkeypatch):
    """Provider queue acceptance is never candidate notification delivery."""
    monkeypatch.setattr(route,"_candidate_identity",lambda **kwargs:"a"*128)
    calls=[]

    class Consent:
        def get(self,**kwargs):
            return {"status":"OPTED_IN","principal_id":ACTOR.identity_id,
                    "source_subject_sha3_512":"a"*128}

    class Outbox:
        def __init__(self,*args):
            pass

        def get(self,**kwargs):
            assert kwargs["tenant_id"]==TENANT
            return {"tenant_id":TENANT,"candidate_id":CANDIDATE,
                    "interview_id":"IVS-A","interview_revision":2,
                    "status":"QUEUED","revision":1}

        def record_receipt(self,**kwargs):
            calls.append(kwargs)
            return {"status":"CANDIDATE_CONFIRMED","revision":2}

    class Sessions:
        def __init__(self,*args):
            pass

        def get(self,**kwargs):
            return {"candidate_id":CANDIDATE,"revision":2,"status":"SCHEDULED"}

    class DB(dict):
        def __getitem__(self,key):
            return object()

    monkeypatch.setattr(route,"InterviewInvitationOutbox",Outbox)
    monkeypatch.setattr(route,"InterviewSessionRegistry",Sessions)
    _execute(monkeypatch,DB(),object(),Consent())
    with pytest.raises(HTTPException) as captured:
        asyncio.run(route.respond_to_interview_invitation(
            candidate_id=CANDIDATE,invitation_id="IVI-A",
            body=route.CandidateInterviewResponse(
                expected_invitation_revision=1,confirmed=True,
            ),idempotency_key="rsvp-one",tenant_id=TENANT,identity=ACTOR,
        ))
    assert captured.value.status_code==409
    assert captured.value.detail=="INTERVIEW_DELIVERED_INVITATION_REQUIRED"
    assert not calls


def test_hr_readiness_does_not_offer_invite_without_candidate_optin(monkeypatch):
    """Read-only HR projection blocks queue while the consent source is absent."""
    interview="IVS-"+"A"*32
    context=SimpleNamespace(tenant_id=TENANT,
                            identity=SimpleNamespace(identity_id="hr-manager"))
    class Sessions:
        def get(self,**kwargs):
            return {"candidate_id":CANDIDATE,"interview_id":interview,
                    "candidate_revision":3,"requisition_id":"REQ-A",
                    "revision":2,"status":"SCHEDULED"}

    class ConsentRegistry:
        def __init__(self,*args):
            pass

        def get(self,**kwargs):
            return None

    monkeypatch.setattr(hr,"_source_transaction",
        lambda query,*,mutate: query(Sessions(),object(),object(),object()))
    def admit_candidate(hiring, requisitions, *, tenant, candidate_id,
                        expected_revision, requisition_id, tx):
        assert tenant == TENANT
        assert candidate_id == CANDIDATE
        assert expected_revision == 3
        assert requisition_id == "REQ-A"
        assert tx is not None
    monkeypatch.setattr(hr, "_admit_candidate", admit_candidate)
    monkeypatch.setattr(hr,"get_database",lambda:{
        hr.CONTACT_CONSENTS:object(),hr.CONTACT_CONSENT_EVENTS:object(),
    })
    monkeypatch.setattr(hr,"InterviewContactConsentRegistry",ConsentRegistry)
    monkeypatch.setattr(hr,"candidate_subject_binding",lambda **kwargs:"b"*128)
    class Hiring:
        def get_candidate(self, **kwargs):
            return SimpleNamespace(candidate_profile_reference="profile://current")
    monkeypatch.setattr(hr,"_source_transaction",
        lambda query,*,mutate: query(Sessions(),Hiring(),object(),object()))
    response=asyncio.run(hr.read_interview_invitation_readiness(
        candidate_id=CANDIDATE,interview_id=interview,context=context,
    ))
    assert response["status"]=="CANDIDATE_CONSENT_REQUIRED"
    assert response["can_queue"] is False




def test_candidate_portal_denies_enrollment_bound_to_superseded_profile(monkeypatch):
    """A prior candidate principal cannot reuse an enrollment after profile rebind."""
    from datetime import datetime, timedelta, timezone
    now = datetime.now(timezone.utc)
    monkeypatch.setattr(route, "candidate_subject_binding", lambda **kwargs: "a" * 128)

    class Lifecycle:
        def get_candidate(self, **kwargs):
            return SimpleNamespace(candidate_id=CANDIDATE,
                                   candidate_profile_reference="profile://replacement")

    class Enrollments:
        def find_one(self, *args, **kwargs):
            return {
                "tenant_id": TENANT, "candidate_id": CANDIDATE,
                "principal_id": ACTOR.identity_id, "role": "CANDIDATE",
                "state": "ACTIVE", "approval_state": "APPROVED",
                "revoked_at": None, "valid_from": now - timedelta(minutes=1),
                "valid_until": now + timedelta(minutes=10),
                "subject_binding_sha3_512": "b" * 128,
            }

    db = {route.CandidatePortalSessionAdmission.COLLECTION: Enrollments()}
    with pytest.raises(HTTPException) as captured:
        route._candidate_identity(
            db=db, lifecycle=Lifecycle(), tenant=TENANT,
            candidate_id=CANDIDATE, identity=ACTOR, tx=object(),
        )
    assert captured.value.status_code == 403

# ARTIFACT: tests/unit/test_hr19_candidate_consent_portal_http.py
# VERSION: v2.0.3-STALE-IDENTITY-BINDING-CERT
# AUTHORITY BOUNDARY: Current candidate principal and approved enrollment only.
# TENANT POSTURE: Exact tenant and candidate source.
# FAIL-CLOSED POSTURE: No consent/delivery/RSVP without EOS proof.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
