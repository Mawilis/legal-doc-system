"""TITLE: WILSY HR19 protected international applicant contact admission tests.
VERSION: v1.0.0-HR19-E164-PROTECTED-APPLICANT-CONTRACT
AUTHORITY: WILSY OS Core Governance.
EPITOME: Require E.164 for optional phone in encrypted applicant custody.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr19_applicant_e164.py
COLLABORATION / OWNERSHIP: protected_applicant_profile_registry and candidate intake.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.0.0-HR19-E164-PROTECTED-APPLICANT-CONTRACT tests valid global,
    omitted and invalid contact at the canonical privacy/PII storage boundary.
COMPLIANCE: AGENTS.md; POPIA section 19; ITU-T E.164.
SECURITY / PRIVACY POSTURE: Synthetic contact and email values; no real candidate.
TENANT BOUNDARY: Pure schema check; authenticated registry controls remain unchanged.
AUTHORITY BOUNDARY: Contact formatting never proves ownership or consent.
FINANCIAL AUTHORITY BOUNDARY: No finances.
"""
from __future__ import annotations

import json

import pytest

from tools.eos.saas.hr.protected_applicant_profile_registry import (
    _profile_bytes, ApplicantProfileError,
)

BASE={
    "legal_given_name":"Synthetic",
    "legal_family_name":"Applicant",
    "contact_email":"example@example.test",
}


@pytest.mark.parametrize("phone",["+27821234567","+447911123456","+12025550123"])
def test_protected_profile_accepts_canonical_international_phone(phone):
    """Each valid E.164 number persists in the encrypted-field input packet."""
    encoded=_profile_bytes({**BASE,"contact_phone":phone})
    assert json.loads(encoded)["contact_phone"]==phone


def test_protected_profile_phone_remains_optional():
    """No telephone number is required to register an application."""
    encoded=_profile_bytes(BASE)
    assert "contact_phone" not in json.loads(encoded)


@pytest.mark.parametrize("phone",[
    "0821234567", "020 7946 0123", "123", "00447911123456",
    "+012345678", "+1234567890123456", "+27 82 1234567", "+44-7911-123456",
    "++27821234567",
])
def test_protected_profile_rejects_non_e164_phone(phone):
    """No raw or incorrectly formatted contact bypasses client admission."""
    with pytest.raises(ApplicantProfileError,match="APPLICANT_PROFILE_PHONE_E164_REQUIRED"):
        _profile_bytes({**BASE,"contact_phone":phone})


# ARTIFACT: tests/unit/test_hr19_applicant_e164.py
# VERSION: v1.0.0-HR19-E164-PROTECTED-APPLICANT-CONTRACT
# AUTHORITY BOUNDARY: Formatting only, identity/consent never inferred.
# TENANT POSTURE: Existing KMS/EOS tenant authority unchanged.
# FAIL-CLOSED POSTURE: Invalid nonempty contact never reaches encrypted custody.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
