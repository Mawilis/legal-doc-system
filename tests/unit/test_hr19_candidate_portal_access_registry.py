"""TITLE: WILSY OS candidate access work registry authority regression.
VERSION: v1.0.0-HR19-CANDIDATE-ACCESS-CONTRACT
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Verify exact-tenant onboarding request audit, idempotent replay and
    no false issued email, consent or candidate principal in public receipt.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr19_candidate_portal_access_registry.py
COLLABORATION / OWNERSHIP: HR19 candidate access registry and interview source route.
CERTIFICATION / UPDATE DATE: 2026-12-08.
CHANGELOG: v1.0.0-HR19-CANDIDATE-ACCESS-CONTRACT covers durable request-only
    semantics, exact tenant/revision lookup and command fingerprint conflicts.
COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
SECURITY / PRIVACY POSTURE: Synthetic selectors; no real contact data.
TENANT BOUNDARY: Distinct tenant and source-revision comparisons.
AUTHORITY BOUNDARY: Request recording must never grant identity or send email.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

import pytest

from tools.eos.saas.hr.candidate_portal_access_registry import (
    CandidatePortalAccessRegistry,
    CandidatePortalAccessConflict,
    CandidatePortalAccessError,
)


class Collection:
    """Minimal strict fake for caller-session transactional registry operations."""

    def __init__(self) -> None:
        self.rows: list[dict] = []

    def create_index(self, *args, **kwargs):
        """Accept declarations without weakening the registry constraints."""
        return kwargs.get("name")

    def find_one(self, selector, *, session=None):
        """Return only exact filtered rows with a mandatory transaction marker."""
        assert session is not None
        for record in self.rows:
            if all(record.get(key) == value for key, value in selector.items()):
                return dict(record)
        return None

    def insert_one(self, record, *, session=None):
        """Record an insert only within caller-provided transaction context."""
        assert session is not None
        self.rows.append(dict(record))


def _setup():
    requests, events = Collection(), Collection()
    CandidatePortalAccessRegistry.ensure_indexes(requests, events)
    return CandidatePortalAccessRegistry(requests, events), requests, events


def _command(**changes):
    params = {
        "tenant_id": "tenant-A", "candidate_id": "CND-TEST",
        "interview_id": "IVS-TEST", "interview_revision": 2,
        "source_fingerprint": "a" * 128, "actor_principal_id": "hr-manager",
        "idempotency_key": "command-1", "session": object(),
    }
    return dict(params, **changes)


def test_access_request_is_neither_activation_nor_email_delivery():
    """Persist one audit event, exposing no contact identity, token or email."""
    registry, requests, events = _setup()
    receipt = registry.request(**_command())
    assert receipt["status"] == "REQUESTED"
    assert receipt["activation_email_status"] == "NOT_ISSUED"
    assert receipt["identity_status"] == "INDEPENDENT_ENROLLMENT_REQUIRED"
    assert receipt["request_id"].startswith("CPA-")
    assert len(requests.rows) == 1 and len(events.rows) == 1
    assert all("email" not in key.lower() or key == "activation_email_status"
               for key in receipt)
    assert "token" not in str(receipt).lower()
    assert registry.get(tenant_id="tenant-A", candidate_id="CND-TEST",
        interview_id="IVS-TEST", interview_revision=2, session=object()) == receipt


def test_exact_command_replay_returns_receipt_without_duplicate_side_effect():
    """Same fingerprint and key replay exactly, different fingerprint denies."""
    registry, requests, events = _setup()
    first = registry.request(**_command())
    second = registry.request(**_command())
    assert second == first
    assert len(requests.rows) == len(events.rows) == 1
    with pytest.raises(CandidatePortalAccessConflict, match="REPLAY_CONFLICT"):
        registry.request(**_command(source_fingerprint="b" * 128))


def test_current_revision_and_tenant_do_not_leak_cross_scope():
    """Different candidate/tenant/revision must never resolve other's request."""
    registry, _, _ = _setup()
    registry.request(**_command())
    for different in [
        {"tenant_id": "tenant-B"}, {"candidate_id": "CND-OTHER"},
        {"interview_revision": 3}, {"interview_id": "IVS-OTHER"},
    ]:
        query = dict(tenant_id="tenant-A", candidate_id="CND-TEST",
            interview_id="IVS-TEST", interview_revision=2, session=object())
        assert registry.get(**dict(query, **different)) is None
    with pytest.raises(CandidatePortalAccessConflict, match="ALREADY_REQUESTED"):
        registry.request(**_command(idempotency_key="different-command"))


def test_invalid_evidence_and_missing_transaction_fail_closed():
    """A form cannot fabricate provider, enrollment or source authorization."""
    registry, _, _ = _setup()
    with pytest.raises(CandidatePortalAccessError, match="SOURCE_PROOF_INVALID"):
        registry.request(**_command(source_fingerprint="not-a-digest"))
    with pytest.raises(CandidatePortalAccessError, match="TRANSACTION_REQUIRED"):
        registry.request(**_command(session=None))
    with pytest.raises(CandidatePortalAccessError, match="REVISION_INVALID"):
        registry.request(**_command(interview_revision=True))


# ARTIFACT: tests/unit/test_hr19_candidate_portal_access_registry.py
# VERSION: v1.0.0-HR19-CANDIDATE-ACCESS-CONTRACT
# AUTHORITY BOUNDARY: These tests do not send email or create an identity.
# TENANT POSTURE: Exact tenant/current interview revision.
# FAIL-CLOSED POSTURE: Missing or conflicting source denied.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
