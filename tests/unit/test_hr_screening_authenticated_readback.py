"""TITLE: WILSY HR Authenticated Identity Readback Contract Tests.
VERSION: v1.1.2-DURABLE-REVIEWER-SOURCE-CERT
AUTHORITY: CI read-only identity source verification.
EPITOME: Confirm release probe rejects incorrect candidate, tenant, reviewer or excessive PII and admits only scoped source-readback projection.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr_screening_authenticated_readback.py
COLLABORATION / OWNERSHIP: EOS release production readback.
CERTIFICATION / UPDATE DATE: 2026-12-09.
CHANGELOG: v1.1.2-DURABLE-REVIEWER-SOURCE-CERT pins the durable reviewer source in the exact ten-field identity projection.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic names, no credentials or network.
TENANT BOUNDARY: Exact scope remains mandatory.
AUTHORITY BOUNDARY: Pure response validation tests.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from urllib.request import Request
import pytest

from tools.eos.deployment.hr_screening_authenticated_readback import (
    verify_identity, _DenyRedirect,
)

VALID = {
    "candidate_given_name":"Example",
    "candidate_family_name":"Applicant",
    "reviewer_display_name":"Example Reviewer",
    "candidate_id":"CND-001",
    "requisition_id":"REQ-002",
    "reviewer_principal_id":"PID-003",
    "tenant_id":"tenant-004",
    "candidate_name_source":"EOS_PROTECTED_APPLICANT_PROFILE",
    "reviewer_name_source":"EOS_DURABLE_PRINCIPAL_PROFILE",
    "reviewer_capacity":"HR_MANAGER",
}


def check(body):
    return verify_identity(body,tenant="tenant-004",candidate="CND-001",
                           requisition="REQ-002",principal="PID-003")


def test_valid_source_exact_readback():
    assert check(VALID) == []


def test_tenant_or_candidate_mismatch_fails():
    assert "EOS_SCOPE_OR_PRINCIPAL_MISMATCH" in check({**VALID,"tenant_id":"other"})
    assert "EOS_SCOPE_OR_PRINCIPAL_MISMATCH" in check({**VALID,"candidate_id":"CND-OTHER"})
    assert "EOS_SCOPE_OR_PRINCIPAL_MISMATCH" in check({**VALID,"reviewer_principal_id":"PID-OTHER"})


def test_no_names_or_untrusted_identity_source_fail():
    assert "EOS_NAMED_IDENTITY_UNAVAILABLE" in check({**VALID,"candidate_given_name":""})
    assert "EOS_IDENTITY_SOURCE_INVALID" in check({**VALID,"candidate_name_source":"MANUAL"})


def test_unavailable_reviewer_capacity_blocks_release():
    assert "EOS_REVIEWER_CAPACITY_UNAVAILABLE" in check({
        **VALID, "reviewer_capacity":"CAPACITY_NOT_AVAILABLE",
    })


def test_unexpected_profile_fields_are_rejected_by_exact_projection():
    for field in ("birth_date", "home_address", "identity_number", "private_notes"):
        assert "PROTECTED_PROFILE_EXCESS_DATA" in check({
            **VALID, field:"synthetic-confidential-value",
        })


def test_leaked_contact_details_block_release():
    assert "PROTECTED_PROFILE_EXCESS_DATA" in check({
        **VALID,"contact_email":"hidden@example.invalid",
    })


def test_bearer_token_is_never_forwarded_through_http_redirect():
    request = Request(
        "https://eos.example.invalid/api/hr/hiring/candidates/CND-001/screening-identity",
        headers={"Authorization": "Bearer synthetic-not-a-real-token"},
    )
    handler = _DenyRedirect()
    with pytest.raises(ValueError, match="EOS_IDENTITY_REDIRECT_NOT_ALLOWED"):
        handler.redirect_request(
            request, None, 302, "Found", {},
            "https://another-domain.example.invalid/collect",
        )


# ARTIFACT: tests/unit/test_hr_screening_authenticated_readback.py
# VERSION: v1.1.2-DURABLE-REVIEWER-SOURCE-CERT
# AUTHORITY BOUNDARY: Tests only; no PII or IAM mutation.
# TENANT POSTURE: Synthetic exact scope.
# FAIL-CLOSED POSTURE: Wrong principal, scope, missing name or excess data rejects release.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
