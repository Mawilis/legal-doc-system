"""TITLE: WILSY OS candidate activation token custody certification.
VERSION: v1.0.0-HR19-CANDIDATE-ACTIVATION-REGRESSION
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Test digest-only short-lived token custody, single use, source isolation,
    consent separation and strict WILSY OS platform sender-domain policy.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr19_candidate_activation_challenge.py
COLLABORATION / OWNERSHIP: HR19 candidate activation challenge custody.
CERTIFICATION / UPDATE DATE: 2026-12-08.
CHANGELOG: v1.0.0-HR19-CANDIDATE-ACTIVATION-REGRESSION establishes exact
    single-use, expiry, replay, unauthorized tenant and domain-denial checks.
COMPLIANCE: AGENTS.md; sovereign semantic status mandate; POPIA s19.
SECURITY / PRIVACY POSTURE: Synthetic tokens, no protected contact.
TENANT BOUNDARY: Test exact tenant, candidate, interview and source revision.
AUTHORITY BOUNDARY: Redemption does not grant identity/consent or prove email.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from tools.eos.saas.hr.candidate_portal_activation_challenge import (
    CandidatePortalActivationChallenge, CandidateActivationError,
    LIFETIME_SECONDS,
)


class Tx:
    """Minimal active transactional marker for isolated storage tests."""

    in_transaction = True


class Events:
    """Capture append-only events without returning secrets."""

    def __init__(self):
        self.rows = []

    def create_index(self, *args, **kwargs):
        return kwargs["name"]

    def insert_one(self, row, *, session):
        assert session.in_transaction
        self.rows.append(dict(row))


class Challenges:
    """Exact-match CAS fake preserving source-scope/expiry clauses."""

    def __init__(self):
        self.rows = []

    def create_index(self, *args, **kwargs):
        return kwargs["name"]

    def insert_one(self, row, *, session):
        assert session.in_transaction
        self.rows.append(dict(row))

    def find_one_and_update(self, selector, update, *, return_document, session):
        assert session.in_transaction
        for row in self.rows:
            matches = True
            for key, expected in selector.items():
                actual = row.get(key)
                if isinstance(expected, dict) and "$gt" in expected:
                    matches &= actual > expected["$gt"]
                else:
                    matches &= actual == expected
            if matches:
                row.update(update["$set"])
                return dict(row)
        return None


def setup():
    """Bind the digest-only registry to strict mock collections."""
    challenges, events = Challenges(), Events()
    CandidatePortalActivationChallenge.ensure_indexes(challenges, events)
    return CandidatePortalActivationChallenge(challenges, events), challenges, events


def params(**changes):
    """Create synthetic exact-bound issuance inputs."""
    values = {
        "tenant_id": "tenant-A", "candidate_id": "CND-A",
        "interview_id": "IVS-A", "interview_revision": 2,
        "access_request_id": "CPA-A",
        "issuer_principal_id": "approved-activation-issuer",
        "source_fingerprint": "a" * 128,
        "approved_contact_fingerprint": "b" * 128,
        "approved_sender_domain": "wilsyos.co.za",
        "session": Tx(),
        "now": datetime(2026, 12, 8, 12, tzinfo=timezone.utc),
    }
    return {**values, **changes}


def redeem_args(receipt, source, **changes):
    """Bind activation proof to exact tenant/contact/current revision."""
    values = {
        "token": receipt.token, "tenant_id": source["tenant_id"],
        "candidate_id": source["candidate_id"],
        "interview_id": source["interview_id"],
        "interview_revision": source["interview_revision"],
        "access_request_id": source["access_request_id"],
        "verified_contact_fingerprint": source["approved_contact_fingerprint"],
        "session": Tx(), "now": source["now"] + timedelta(seconds=1),
    }
    return {**values, **changes}


def test_issue_and_redeem_are_digest_only_and_not_candidate_admission():
    """One current proof is consumed atomically but grants no IAM or consent."""
    service, challenges, events = setup()
    source = params()
    receipt = service.issue(**source)
    assert len(receipt.token) >= 32
    assert receipt.expires_at == source["now"] + timedelta(seconds=LIFETIME_SECONDS)
    assert receipt.token not in repr(receipt)
    assert receipt.token not in str(challenges.rows)
    assert len(challenges.rows[0]["token_sha3_512"]) == 128
    assert events.rows[0]["action"] == "ISSUED"
    outcome = service.redeem(**redeem_args(receipt, source))
    assert outcome["state"] == "REDEEMED"
    assert outcome["identity_status"] == "INDEPENDENT_ADMISSION_REQUIRED"
    assert outcome["consent_status"] == "NOT_GRANTED"
    assert outcome["email_delivery_status"] == "NOT_INFERRED"
    assert [e["action"] for e in events.rows] == ["ISSUED", "REDEEMED"]
    with pytest.raises(CandidateActivationError, match="NOT_REDEEMABLE"):
        service.redeem(**redeem_args(receipt, source))


@pytest.mark.parametrize("override", [
    {"tenant_id": "tenant-B"},
    {"candidate_id": "CND-B"},
    {"interview_id": "IVS-B"},
    {"interview_revision": 3},
    {"access_request_id": "CPA-B"},
    {"verified_contact_fingerprint": "c" * 128},
])
def test_cross_scope_cannot_redeem_credential(override):
    """Every component of candidate issuer source binding must match exactly."""
    service, challenges, _ = setup()
    source = params()
    receipt = service.issue(**source)
    with pytest.raises(CandidateActivationError, match="NOT_REDEEMABLE"):
        service.redeem(**redeem_args(receipt, source, **override))
    assert challenges.rows[0]["state"] == "ISSUED"


def test_expiry_and_revocation_fail_closed():
    """Expired or revoked proof cannot turn into a candidate login."""
    service, challenges, _ = setup()
    source = params()
    receipt = service.issue(**source)
    with pytest.raises(CandidateActivationError, match="NOT_REDEEMABLE"):
        service.redeem(**redeem_args(receipt, source, now=receipt.expires_at))
    challenges.rows[0]["revoked_at"] = source["now"]
    with pytest.raises(CandidateActivationError, match="NOT_REDEEMABLE"):
        service.redeem(**redeem_args(receipt, source))


def test_platform_sender_cannot_use_corporate_domain():
    """wilsy.co.za is corporate, never platform activation sender identity."""
    service, challenges, _ = setup()
    with pytest.raises(CandidateActivationError, match="PLATFORM_DOMAIN_DENIED"):
        service.issue(**params(approved_sender_domain="wilsy.co.za"))
    assert challenges.rows == []


def test_issuance_requires_active_transaction_and_exact_contact_source():
    """Reject unauthorized persistence seam and manufactured contact proof."""
    service, _, _ = setup()
    with pytest.raises(CandidateActivationError, match="TRANSACTION_REQUIRED"):
        service.issue(**params(session=None))
    with pytest.raises(CandidateActivationError, match="CONTACT_PROOF_INVALID"):
        service.issue(**params(approved_contact_fingerprint="unsafe"))
    with pytest.raises(CandidateActivationError, match="REVISION_INVALID"):
        service.issue(**params(interview_revision=True))


# ARTIFACT: tests/unit/test_hr19_candidate_activation_challenge.py
# VERSION: v1.0.0-HR19-CANDIDATE-ACTIVATION-REGRESSION
# AUTHORITY BOUNDARY: Token redemption never grants identity, consent or delivery.
# TENANT POSTURE: Exact current source, independent contact verification.
# FAIL-CLOSED POSTURE: Replay, expiry, revocation, wrong domain and cross-scope deny.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
