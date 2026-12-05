"""TITLE: WILSY OS Current External Identity Issuer Accreditation Tests
VERSION: v1.0.0-P0-EXTERNAL-ISSUER-ACCREDITATION-CURRENTNESS-CERT
AUTHORITY: Synthetic current independent issuer accreditation source only.
EPITOME: No employee identity or work admission without nonexpired unique,
         independently verified accreditation and exact pinned public key.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_identity_issuer_accreditation_currentness.py
COLLABORATION / OWNERSHIP: Issuer trust governance, identity binding, HR03.
CERTIFICATION / UPDATE DATE: 2026-12-04
CHANGELOG: v1.0.0-P0-EXTERNAL-ISSUER-ACCREDITATION-CURRENTNESS-CERT
           verifies revoked, stale, foreign, forged and ambiguous issuer denial.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic public keys and opaque principal IDs.
TENANT BOUNDARY: Exact tenant and source public key hash.
AUTHORITY BOUNDARY: Read only; no external accreditation issued.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

import base64
from datetime import datetime, timedelta, timezone
from hashlib import sha3_512

import pytest

from tools.eos.workforce.service.identity_issuer_accreditation_currentness import (
    ACCREDITATIONS, IdentityIssuerAccreditationDenied,
    require_current_identity_issuer_accreditation,
)

NOW = datetime(2026, 12, 4, 12, tzinfo=timezone.utc)


class Cursor(list):
    def limit(self, count):
        return Cursor(self[:count])


class Records:
    def __init__(self, items):
        self.items = items
        self.queries = []

    def find(self, query, projection, *, session):
        assert session is not None
        self.queries.append(query)
        return Cursor([
            item for item in self.items if all(item.get(k) == v for k, v in query.items())
        ])


def sources():
    pub = bytes([19]) * 32
    digest = sha3_512(pub).hexdigest()
    trust = {
        "tenant_id": "tenant-a", "issuer_id": "issuer-a",
        "trust_key_id": "key-a", "status": "APPROVED",
        "accreditation_reference": "separately-verified-ref",
        "public_key_base64": base64.b64encode(pub).decode(),
        "public_key_sha3_512": digest, "created_by": "maker-a",
        "approved_by": "checker-a", "external_verified_by": "external-a",
    }
    db = {ACCREDITATIONS: Records([{
        "tenant_id": "tenant-a", "issuer_id": "issuer-a",
        "accreditation_reference": "separately-verified-ref",
        "public_key_sha3_512": digest, "status": "VERIFIED",
        "verified_by": "external-a",
        "expires_at": NOW + timedelta(days=1),
    }])}
    return db, trust


def verify(db, trust):
    return require_current_identity_issuer_accreditation(
        database=db, session=object(), tenant_id="tenant-a",
        trust=trust, observed_at=NOW,
        prohibited_principals=("worker-a", "binding-checker"),
    )


def test_current_independent_verified_accreditation_is_read_only():
    db, trust = sources()
    assert verify(db, trust) is None
    assert db[ACCREDITATIONS].queries[0]["tenant_id"] == "tenant-a"
    assert db[ACCREDITATIONS].queries[0]["public_key_sha3_512"] == trust[
        "public_key_sha3_512"
    ]


@pytest.mark.parametrize("field,value", [
    ("status", "REVOKED"),
    ("expires_at", NOW),
    ("verified_by", "maker-a"),
    ("verified_by", "checker-a"),
    ("verified_by", "binding-checker"),
    ("verified_by", "issuer-a"),
    ("verified_by", "foreign-verifier"),
    ("public_key_sha3_512", "b" * 128),
    ("tenant_id", "foreign"),
])
def test_stale_untrusted_or_foreign_accreditation_denies(field, value):
    db, trust = sources()
    db[ACCREDITATIONS].items[0][field] = value
    with pytest.raises(IdentityIssuerAccreditationDenied):
        verify(db, trust)


def test_duplicate_current_records_or_missing_provenance_deny():
    db, trust = sources()
    db[ACCREDITATIONS].items.append(dict(db[ACCREDITATIONS].items[0]))
    with pytest.raises(IdentityIssuerAccreditationDenied):
        verify(db, trust)
    db, trust = sources()
    trust.pop("external_verified_by")
    with pytest.raises(IdentityIssuerAccreditationDenied):
        verify(db, trust)


def test_tampered_trust_key_or_missing_transaction_denies():
    db, trust = sources()
    trust["public_key_base64"] = base64.b64encode(bytes([20]) * 32).decode()
    with pytest.raises(IdentityIssuerAccreditationDenied):
        verify(db, trust)
    db, trust = sources()
    with pytest.raises(IdentityIssuerAccreditationDenied):
        require_current_identity_issuer_accreditation(
            database=db, session=None, tenant_id="tenant-a",
            trust=trust, observed_at=NOW,
        )
    assert not db[ACCREDITATIONS].queries


# ARTIFACT: tests/unit/test_identity_issuer_accreditation_currentness.py
# VERSION: v1.0.0-P0-EXTERNAL-ISSUER-ACCREDITATION-CURRENTNESS-CERT
# AUTHORITY BOUNDARY: Tests only, no external third-party issuer certified.
# TENANT POSTURE: Exact tenant, signer, source key and independent verifier.
# FAIL-CLOSED POSTURE: Absent/expired/revoked/ambiguous source denies.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
