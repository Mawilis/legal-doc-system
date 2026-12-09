"""WILSY HR screening identity route: exact tenant and protected name contract.

TITLE: WILSY HR Screening Identity Source Tests
VERSION: v1.0.3-PRIVATE-NONCACHEABLE-IDENTITY
AUTHORITY: EOS authenticated screening identity contract
EPITOME: Prove the new endpoint only projects two protected name fields and
         source-owned principal capacity, denying absent identity rather than
         inventing or accepting a caller-supplied name.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr_screening_identity_source.py
COLLABORATION / OWNERSHIP: hiring_lifecycle_router, profile registry and tenant IAM.
CERTIFICATION / UPDATE DATE: 2026-12-09
CHANGELOG: v1.0.3-PRIVATE-NONCACHEABLE-IDENTITY adds source and denial regressions.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic only; no real applicant data.
TENANT BOUNDARY: Exact session tenant controls candidate and encrypted profile lookups.
AUTHORITY BOUNDARY: Tests do not grant IAM or mutate business records.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from __future__ import annotations
from dataclasses import dataclass
from types import SimpleNamespace
import asyncio

import pytest
from fastapi import HTTPException, Response

from tools.eos.api import hiring_lifecycle_router as module


@dataclass
class Candidate:
    candidate_id: str = "CND-TEST"
    requisition_id: str = "REQ-APPROVED"
    candidate_profile_reference: str = "applicant-profile://TEST"
    stage: object = module.CandidateStage.SCREENING


class FakeRegistry:
    def get_candidate(self, *, tenant_id, candidate_id, session):
        assert tenant_id == "browser-tenant-test"
        assert candidate_id == "CND-TEST"
        assert session is not None
        return Candidate()


class FakeProfile:
    def read_profile(self, *, tenant_id, profile_reference, session, expected_requisition_id):
        assert expected_requisition_id == "REQ-APPROVED"
        assert tenant_id == "browser-tenant-test"
        assert profile_reference == Candidate.candidate_profile_reference
        assert session is not None
        return {
            "legal_given_name": "Sample",
            "legal_family_name": "Applicant",
            "contact_email": "never.return@example.invalid",
            "contact_phone": "+27000000000",
        }


def _context(username="Reviewed Operator"):
    return SimpleNamespace(
        tenant_id="browser-tenant-test",
        identity=SimpleNamespace(identity_id="EOS-PRINCIPAL", username=username),
        decision=SimpleNamespace(business_role="HR_MANAGER"),
    )


def test_screening_identity_returns_only_bounded_profile_names(monkeypatch):
    monkeypatch.setattr(module, "get_database", lambda: object())
    monkeypatch.setattr(module, "_profile_registry", lambda db, *, initialize_indexes: FakeProfile() if initialize_indexes is False else None)
    monkeypatch.setattr(
        module, "_transaction",
        lambda callback, **kwargs: callback(FakeRegistry(), object()),
    )
    response = Response()
    result = asyncio.run(module.read_screening_identity(
        "CND-TEST", response=response, context=_context(),
    ))
    assert response.headers["cache-control"] == "no-store, private"
    assert response.headers["pragma"] == "no-cache"
    assert result["candidate_given_name"] == "Sample"
    assert result["candidate_family_name"] == "Applicant"
    assert result["candidate_name_source"] == "EOS_PROTECTED_APPLICANT_PROFILE"
    assert result["reviewer_display_name"] == "Reviewed Operator"
    assert result["reviewer_capacity"] == "HR_MANAGER"
    assert result["tenant_id"] == "browser-tenant-test"
    assert set(result).isdisjoint({"contact_email", "contact_phone", "identity_document"})


def test_screening_identity_rejects_non_screening_stage_without_decrypt(monkeypatch):
    class NonScreeningRegistry(FakeRegistry):
        def get_candidate(self, *, tenant_id, candidate_id, session):
            candidate = super().get_candidate(
                tenant_id=tenant_id, candidate_id=candidate_id, session=session,
            )
            candidate.stage = module.CandidateStage.APPLIED
            return candidate

    class NeverDecrypt(FakeProfile):
        def read_profile(self, **kwargs):
            raise AssertionError("profile must not decrypt for non-screening stage")

    monkeypatch.setattr(module, "get_database", lambda: object())
    monkeypatch.setattr(module, "_profile_registry",
                        lambda db, *, initialize_indexes: NeverDecrypt())
    monkeypatch.setattr(module, "_transaction",
                        lambda callback, **kwargs: callback(NonScreeningRegistry(), object()))
    with pytest.raises(HTTPException) as exc:
        asyncio.run(module.read_screening_identity("CND-TEST", response=Response(), context=_context()))
    assert exc.value.status_code == 409
    assert exc.value.detail == "HR_SCREENING_STAGE_REQUIRED"


def test_screening_identity_denies_absent_reviewer_name(monkeypatch):
    monkeypatch.setattr(module, "get_database", lambda: object())
    monkeypatch.setattr(module, "_profile_registry", lambda db, *, initialize_indexes: FakeProfile() if initialize_indexes is False else None)
    monkeypatch.setattr(
        module, "_transaction",
        lambda callback, **kwargs: callback(FakeRegistry(), object()),
    )
    with pytest.raises(HTTPException) as exc:
        asyncio.run(module.read_screening_identity(
            "CND-TEST", response=Response(), context=_context(username=None),
        ))
    assert exc.value.status_code == 503
    assert exc.value.detail == "REVIEWER_NAMED_IDENTITY_UNAVAILABLE"


# ARTIFACT: tests/unit/test_hr_screening_identity_source.py
# VERSION: v1.0.3-PRIVATE-NONCACHEABLE-IDENTITY
# AUTHORITY BOUNDARY: Tests only; no IAM mutation.
# TENANT POSTURE: Synthetic exact-scope contract.
# FAIL-CLOSED POSTURE: Missing names do not become printable identities.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
