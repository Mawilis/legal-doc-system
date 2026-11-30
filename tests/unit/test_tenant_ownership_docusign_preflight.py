"""Tests for DocuSign documentary evidence preflight (Issue #300).

TITLE: WILSY DocuSign Governance Evidence Preflight Tests
VERSION: v1.0.0-SIGNING-PREFLIGHT-CERT
AUTHORITY: Isolated test vectors only.
EPITOME: Exact tenant, principal, envelope, signer event, and no IAM promotion.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_tenant_ownership_docusign_preflight.py
COLLABORATION / OWNERSHIP: WILSY EOS security.
CERTIFICATION / UPDATE DATE: 2026-11-30
CHANGELOG: v1.0.0-SIGNING-PREFLIGHT-CERT checks fail-closed documentary intake.
COMPLIANCE: POPIA section 19; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic event emails; no access code values.
TENANT BOUNDARY: Canonical WILSY exact match.
AUTHORITY BOUNDARY: Preflight result cannot grant Owner or enroll a root.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from dataclasses import replace
from datetime import datetime, timezone, timedelta
import pytest

from tools.eos.auth.tenant_ownership_docusign_preflight import (
    CANONICAL_TENANT, CASE, PRINCIPAL, ENVELOPE,
    CompletedEnvelopeTranscript, SignerEvent,
    SigningEvidencePreflightError, validate_completed_envelope,
)


def transcript() -> CompletedEnvelopeTranscript:
    baseline = datetime(2026, 11, 30, 5, 54, 30, tzinfo=timezone.utc)
    return CompletedEnvelopeTranscript(
        envelope_id=ENVELOPE, status="Completed",
        tenant_id=CANONICAL_TENANT, recovery_case=CASE,
        principal_id=PRINCIPAL, document_sha256="a" * 64,
        certificate_sha256="b" * 64,
        signers=(
            SignerEvent("Wilson Khanyezi", "founder@example.test", baseline, "Email + Access Code"),
            SignerEvent("Siyabonga Khanyezi", "verifier@example.test", baseline+timedelta(minutes=7), "Email + Access Code"),
            SignerEvent("Ray Ngilazi", "approver@example.test", baseline+timedelta(minutes=8), "Email + Access Code"),
        ),
    )


def test_three_separate_signer_events_are_documentary_only() -> None:
    receipt = validate_completed_envelope(transcript())
    assert receipt.signer_count == 3
    assert receipt.can_enroll_roots is False
    assert receipt.can_grant_owner is False
    assert receipt.status == "DOCUMENTARY_SIGNING_EVENTS_MATCHED_NOT_GOVERNANCE_VERIFIED"


@pytest.mark.parametrize("changed, error", [
    ({"tenant_id": "WILSYTENANT-4CD2FZ40"}, "ENVELOPE_CASE_BINDING_FAILED"),
    ({"recovery_case": "OTHER-CASE"}, "ENVELOPE_CASE_BINDING_FAILED"),
    ({"principal_id": "OTHER"}, "ENVELOPE_CASE_BINDING_FAILED"),
    ({"envelope_id": "13AEAC3F-C7B8-825D-81EF-E6A9A549502B"}, "ENVELOPE_CASE_BINDING_FAILED"),
    ({"status": "Sent"}, "ENVELOPE_CASE_BINDING_FAILED"),
    ({"document_sha256": "not-sha"}, "EVIDENCE_DIGEST_INVALID"),
    ({"certificate_sha256": "not-sha"}, "EVIDENCE_DIGEST_INVALID"),
])
def test_wrong_scope_or_incomplete_documents_denied(changed, error) -> None:
    with pytest.raises(SigningEvidencePreflightError, match=error):
        validate_completed_envelope(replace(transcript(), **changed))


def test_distinct_event_count_required() -> None:
    item = transcript()
    with pytest.raises(SigningEvidencePreflightError, match="THREE_SEPARATE_EVENTS_REQUIRED"):
        validate_completed_envelope(replace(item, signers=item.signers[:2]))


def test_shared_signer_email_not_independent() -> None:
    item = transcript()
    signer = replace(item.signers[2], email=item.signers[1].email)
    with pytest.raises(SigningEvidencePreflightError, match="SHARED_RECIPIENT_ADDRESS"):
        validate_completed_envelope(replace(item, signers=(*item.signers[:2], signer)))


def test_swapped_signer_or_time_denied() -> None:
    item = transcript()
    with pytest.raises(SigningEvidencePreflightError, match="SIGNING_ORDER_OR_NAME_MISMATCH"):
        validate_completed_envelope(replace(item, signers=(item.signers[1], item.signers[0], item.signers[2])))
    signer = replace(item.signers[2], signed_at=item.signers[1].signed_at)
    with pytest.raises(SigningEvidencePreflightError, match="SIGNING_ORDER_TIME_INVALID"):
        validate_completed_envelope(replace(item, signers=(*item.signers[:2], signer)))


def test_email_authentication_cannot_be_invented() -> None:
    item = transcript()
    signer = replace(item.signers[1], signing_method="Email + ID Verified")
    with pytest.raises(SigningEvidencePreflightError, match="SIGNER_EVENT_INVALID"):
        validate_completed_envelope(replace(item, signers=(item.signers[0], signer, item.signers[2])))


# ARTIFACT: tests/unit/test_tenant_ownership_docusign_preflight.py
# VERSION: v1.0.0-SIGNING-PREFLIGHT-CERT
# AUTHORITY BOUNDARY: Test-only signed-event reconciliation, no root grants.
# TENANT POSTURE: No tenant or case substitution.
# FAIL-CLOSED POSTURE: Missing or substituted evidence fails.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
