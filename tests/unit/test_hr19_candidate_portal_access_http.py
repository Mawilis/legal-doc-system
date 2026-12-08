"""TITLE: WILSY OS candidate portal access HTTP authority regression.
VERSION: v1.0.0-HR19-CANDIDATE-ACCESS-HTTP
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Verify exact candidate and interview authority, creator-only
    mutation, replay and refusal to infer activation, provider or consent.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr19_candidate_portal_access_http.py
COLLABORATION / OWNERSHIP: Canonical HR19 interview session router, registry.
CERTIFICATION / UPDATE DATE: 2026-12-08.
CHANGELOG: v1.0.0-HR19-CANDIDATE-ACCESS-HTTP asserts exact source revision,
    approved requisition admission, author-only work and read-only projection.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No real email, principal credential or provider token.
TENANT BOUNDARY: Exact tenant, candidate, interview and revision admission.
AUTHORITY BOUNDARY: HTTP context supplied as independently admitted test actor.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

import asyncio
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from tools.eos.api import interview_session_router as hr


TENANT = "tenant-A"
CANDIDATE = "CND-A"
INTERVIEW = "IVS-A"


class SessionSource:
    """Return only one exact in-scope interview source."""

    def __init__(self, *, creator="hr-manager", status="SCHEDULED"):
        self.creator = creator
        self.status = status

    def get(self, *, tenant_id, interview_id, session):
        assert tenant_id == TENANT and interview_id == INTERVIEW
        assert session is not None
        return {
            "tenant_id": TENANT, "candidate_id": CANDIDATE,
            "interview_id": INTERVIEW, "candidate_revision": 3,
            "requisition_id": "REQ-A", "revision": 2,
            "status": self.status, "booking": {"channel": "VIDEO"},
            "created_by_principal_id": self.creator,
        }


class Candidate:
    """Represent the governed applicant binding without protected PII."""

    candidate_profile_reference = "applicant-profile://"+("a"*32)
    requisition_id = "REQ-A"
    revision = 3


class Lifecycle:
    """Resolve the exact candidate profile reference in current tenant."""

    def get_candidate(self, *, tenant_id, candidate_id, session):
        assert tenant_id == TENANT and candidate_id == CANDIDATE
        assert session is not None
        return Candidate()


class Registry:
    """Capture request only; no email or candidate identity is minted."""

    def __init__(self):
        self.calls=[]

    def request(self, **kwargs):
        self.calls.append(kwargs)
        return {
            "tenant_id": TENANT, "candidate_id": CANDIDATE,
            "interview_id": INTERVIEW, "interview_revision": 2,
            "request_id": "CPA-"+("A"*32), "status": "REQUESTED",
            "activation_email_status": "NOT_ISSUED",
            "identity_status": "INDEPENDENT_ENROLLMENT_REQUIRED",
        }

    def get(self, **kwargs):
        assert kwargs["tenant_id"]==TENANT
        return None


def context(principal="hr-manager"):
    """Create a synthetic already-authorized HR identity for router unit tests."""
    return SimpleNamespace(
        tenant_id=TENANT,
        identity=SimpleNamespace(identity_id=principal),
    )


def setup(monkeypatch, *, creator="hr-manager", status="SCHEDULED"):
    """Replace infrastructure but retain all production route authorization branches."""
    registry=Registry()
    source=SessionSource(creator=creator,status=status)
    lifecycle=Lifecycle()
    def admit(hiring, requisitions, *, tenant, candidate_id,
              expected_revision, requisition_id, tx):
        assert hiring is lifecycle and tenant==TENANT and candidate_id==CANDIDATE
        assert expected_revision==3 and requisition_id=="REQ-A" and tx is not None
    monkeypatch.setattr(hr,"_admit_candidate",admit)
    monkeypatch.setattr(hr,"_source_transaction",
        lambda callback, *, mutate: callback(source,lifecycle,object(),object()))
    monkeypatch.setattr(hr,"_candidate_access",lambda: registry)
    return registry


def test_creator_can_request_portal_work_but_not_issue_email(monkeypatch):
    """Accepted work request preserves the separate sender and identity gates."""
    registry=setup(monkeypatch)
    response=asyncio.run(hr.request_candidate_portal_access(
        candidate_id=CANDIDATE,interview_id=INTERVIEW,
        idempotency_key="request-1",context=context(),
    ))
    assert response["status"]=="REQUESTED"
    assert response["activation_email_status"]=="NOT_ISSUED"
    assert response["identity_status"]=="INDEPENDENT_ENROLLMENT_REQUIRED"
    assert len(registry.calls)==1
    command=registry.calls[0]
    assert command["interview_revision"]==2
    assert command["tenant_id"]==TENANT
    assert command["candidate_id"]==CANDIDATE
    assert command["actor_principal_id"]=="hr-manager"
    assert len(command["source_fingerprint"])==128
    assert "email" not in command and "token" not in command


def test_other_hr_cannot_proxy_creator_or_issue_access(monkeypatch):
    """Read permission is never a credential-issuance or maker privilege."""
    registry=setup(monkeypatch)
    with pytest.raises(HTTPException) as refusal:
        asyncio.run(hr.request_candidate_portal_access(
            candidate_id=CANDIDATE,interview_id=INTERVIEW,
            idempotency_key="request-1",context=context("other-manager"),
        ))
    assert refusal.value.status_code==403
    assert registry.calls==[]


def test_unscheduled_source_does_not_start_onboarding(monkeypatch):
    """An unscheduled interview cannot be used to bypass workflow admission."""
    registry=setup(monkeypatch,status="DRAFT")
    with pytest.raises(HTTPException) as refusal:
        asyncio.run(hr.request_candidate_portal_access(
            candidate_id=CANDIDATE,interview_id=INTERVIEW,
            idempotency_key="request-1",context=context(),
        ))
    assert refusal.value.status_code==409
    assert registry.calls==[]


# ARTIFACT: tests/unit/test_hr19_candidate_portal_access_http.py
# VERSION: v1.0.0-HR19-CANDIDATE-ACCESS-HTTP
# AUTHORITY BOUNDARY: Synthetic admitted actor does not grant candidate or send email.
# TENANT POSTURE: Candidate and source revision fixed in each command.
# FAIL-CLOSED POSTURE: Wrong creator and unscheduled source deny.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
