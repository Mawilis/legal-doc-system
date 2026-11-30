"""Company-operated governance anchor verification tests (Issue #300).

TITLE: WILSY First-Party Governance Authority Certification
VERSION: v1.0.0-FIRST-PARTY-GOVERNANCE-CERT
AUTHORITY: Synthetic isolated appointment fixtures.
EPITOME: First-party delegated governance passes only with fresh real custody.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_tenant_ownership_first_party_authority.py
COLLABORATION / OWNERSHIP: EOS security.
CERTIFICATION / UPDATE DATE: 2026-11-30
CHANGELOG: v1.0.0-FIRST-PARTY-GOVERNANCE-CERT certifies read-only company appointment gates.
COMPLIANCE: POPIA section 19; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Deterministic synthetic public key only.
TENANT BOUNDARY: Canonical WILSY case.
AUTHORITY BOUNDARY: No real appointments or signatures produced by tests.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import pytest
from typing import cast
from tools.eos.auth.tenant_ownership_first_party_authority import (
    FirstPartyAppointment,
    AuthenticatedCompanyAppointmentStore,
    FirstPartyAuthorityError,
    FirstPartyGovernanceAnchorAuthority,
)
from tools.eos.auth.tenant_ownership_governance_signature import IndependentGovernanceAnchor
from tools.eos.auth.tenant_ownership_trust_root_registry import SOLO_FOUNDER_TENANT


class Store:
    def __init__(self, record):
        self.record = record

    def current(self, key_reference, at):
        return self.record


def fixture():
    now = datetime.now(timezone.utc)
    anchor = IndependentGovernanceAnchor(
        verifier_identity="company-governance-verifier",
        key_reference="wilsy-company-governance-key",
        public_key_raw=b"x" * 32,
        authority_scope="TENANT_OWNERSHIP_GOVERNANCE_ENROLLMENT",
        jurisdiction="ZA",
        tenant_id=SOLO_FOUNDER_TENANT,
        effective_from=now - timedelta(days=1),
        effective_until=now + timedelta(days=1),
        appointment_fingerprint="a" * 64,
    )
    return FirstPartyAppointment(
        anchor=anchor,
        resolution_envelope_id="9D81C861-9216-8132-8177-1206CD5FBC7B",
        resolution_document_sha256="b" * 64,
        three_signer_envelope_id="A901002A-9C5C-8645-835D-9FC227E27165",
        three_signer_certificate_sha256="c" * 64,
        independently_attested_by=("company-governance-officer-1", "company-governance-officer-2"),
        appointment_verified_at=now,
        revoked=False,
        custody_verified=True,
    )


def resolve(record):
    verifier = FirstPartyGovernanceAnchorAuthority(store=Store(record))
    return verifier.resolve("wilsy-company-governance-key", datetime.now(timezone.utc))


def test_company_governance_can_be_self_hosted_without_external_service() -> None:
    proof = fixture()
    assert resolve(proof) == proof.anchor


@pytest.mark.parametrize("field,value", [
    ("revoked", True),
    ("custody_verified", False),
    ("resolution_envelope_id", "WRONG-ENVELOPE"),
    ("three_signer_envelope_id", "WRONG-ENVELOPE"),
    ("resolution_document_sha256", "NOT-A-HASH"),
    ("three_signer_certificate_sha256", "NOT-A-HASH"),
    ("independently_attested_by", ("same", "same")),
    ("independently_attested_by", ("company-governance-verifier", "other")),
])
def test_self_asserted_or_wrong_company_evidence_fails(field, value) -> None:
    with pytest.raises(FirstPartyAuthorityError):
        resolve(replace(fixture(), **{field: value}))


def test_wrong_tenant_or_scope_denied() -> None:
    record = fixture()
    for anchor in (
        replace(record.anchor, tenant_id="other-tenant"),
        replace(record.anchor, authority_scope="TENANT_OWNER"),
        replace(record.anchor, jurisdiction="OTHER"),
    ):
        with pytest.raises(FirstPartyAuthorityError):
            resolve(replace(record, anchor=anchor))


def test_stale_or_missing_currentness_denied() -> None:
    record = fixture()
    with pytest.raises(FirstPartyAuthorityError):
        resolve(replace(record, appointment_verified_at=datetime.now(timezone.utc)-timedelta(hours=2)))
    with pytest.raises(FirstPartyAuthorityError):
        resolve(replace(record, revoked=True))


def test_missing_appointment_store_denied() -> None:
    with pytest.raises(FirstPartyAuthorityError):
        FirstPartyGovernanceAnchorAuthority(store=cast(AuthenticatedCompanyAppointmentStore, None))


# ARTIFACT: tests/unit/test_tenant_ownership_first_party_authority.py
# VERSION: v1.0.0-FIRST-PARTY-GOVERNANCE-CERT
# AUTHORITY BOUNDARY: Synthetic verification only; no production trust.
# TENANT POSTURE: Canonical WILSY evidence identifiers.
# FAIL-CLOSED POSTURE: Revoked, stale, unverified identity/custody deny.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
