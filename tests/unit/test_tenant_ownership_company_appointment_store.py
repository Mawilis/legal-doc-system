"""WILSY dual-officer company appointment store certification.

TITLE: Issue 300 Signed Company Appointment Store Tests
VERSION: v1.0.0-SIGNED-COMPANY-APPOINTMENT-CERT
AUTHORITY: Synthetic nonproduction officer key pairs only.
EPITOME: Authenticate two distinct officer signatures; reject shared custody,
forgery, wrong tenant, revoked keys and caller-provided counterfeit pins.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_tenant_ownership_company_appointment_store.py
COLLABORATION / OWNERSHIP: WILSY EOS Security
CERTIFICATION / UPDATE DATE: 2026-11-30
CHANGELOG: v1.0.0-SIGNED-COMPANY-APPOINTMENT-CERT certifies first-party trust.
COMPLIANCE: POPIA section 19; ISO 27001.
SECURITY / PRIVACY POSTURE: Test-generated temporary keys never persist.
TENANT BOUNDARY: WILSY exact-match only.
AUTHORITY BOUNDARY: Test keys cannot appoint real company officers.
FINANCIAL AUTHORITY BOUNDARY: No financial execution.
"""
from dataclasses import replace
from datetime import datetime, timezone, timedelta
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from tools.eos.auth.tenant_ownership_company_appointment_store import (
    CompanyAppointmentStoreError, OfficerSignature, SignedCompanyAppointment,
    SignedCompanyAppointmentStore, company_appointment_signing_message,
)
from tools.eos.auth.tenant_ownership_first_party_authority import (
    FirstPartyGovernanceAnchorAuthority,
)
from tools.eos.auth.tenant_ownership_governance_signature import IndependentGovernanceAnchor
from tools.eos.auth.tenant_ownership_trust_root_registry import SOLO_FOUNDER_TENANT


def _raw(key: Ed25519PrivateKey) -> bytes:
    return key.public_key().public_bytes(
        encoding=serialization.Encoding.Raw, format=serialization.PublicFormat.Raw,
    )


def _valid():
    now = datetime.now(timezone.utc)
    officer_a, officer_b, verifier = (
        Ed25519PrivateKey.generate(), Ed25519PrivateKey.generate(),
        Ed25519PrivateKey.generate(),
    )
    anchor = IndependentGovernanceAnchor(
        verifier_identity="governance-key-operator",
        key_reference="wilsy:governance:independently-approved-v1",
        public_key_raw=_raw(verifier),
        authority_scope="TENANT_OWNERSHIP_GOVERNANCE_ENROLLMENT",
        jurisdiction="ZA",
        tenant_id=SOLO_FOUNDER_TENANT,
        effective_from=now-timedelta(days=1),
        effective_until=now+timedelta(days=1),
        appointment_fingerprint="a"*64,
    )
    unsigned = SignedCompanyAppointment(
        anchor=anchor, resolution_document_sha256="b"*64,
        three_signer_certificate_sha256="c"*64, appointment_verified_at=now,
        officer_signatures=(),
    )
    msg = company_appointment_signing_message(unsigned)
    signed = replace(unsigned, officer_signatures=(
        OfficerSignature("officer-a", officer_a.sign(msg).hex()),
        OfficerSignature("officer-b", officer_b.sign(msg).hex()),
    ))
    pins = {"officer-a":_raw(officer_a), "officer-b":_raw(officer_b)}
    return signed, pins


def test_company_controls_genuine_dual_attested_appointment() -> None:
    record, pins = _valid()
    store = SignedCompanyAppointmentStore(
        appointment=record, trusted_officer_public_keys=pins,
        revoked_officers=frozenset(),
    )
    authority = FirstPartyGovernanceAnchorAuthority(store=store)
    assert authority.resolve(record.anchor.key_reference, record.appointment_verified_at) == record.anchor
    assert store.current("unrelated-key", datetime.now(timezone.utc)) is None


def test_tampered_resolution_hash_denied() -> None:
    record, pins = _valid()
    with pytest.raises(CompanyAppointmentStoreError, match="SIGNATURE_DENIED"):
        SignedCompanyAppointmentStore(
            appointment=replace(record, resolution_document_sha256="d"*64),
            trusted_officer_public_keys=pins, revoked_officers=frozenset(),
        )


def test_forged_approver_signature_denied() -> None:
    record, pins = _valid()
    altered = replace(record.officer_signatures[1], signature_hex="0"*128)
    with pytest.raises(CompanyAppointmentStoreError, match="SIGNATURE_DENIED"):
        SignedCompanyAppointmentStore(
            appointment=replace(record, officer_signatures=(record.officer_signatures[0], altered)),
            trusted_officer_public_keys=pins, revoked_officers=frozenset(),
        )


def test_missing_or_revoked_second_officer_denied() -> None:
    record, pins = _valid()
    for trusted, revoked in (
        ({"officer-a":pins["officer-a"]}, frozenset()),
        (pins, frozenset({"officer-b"})),
    ):
        with pytest.raises(CompanyAppointmentStoreError, match="INDEPENDENCE_DENIED"):
            SignedCompanyAppointmentStore(
                appointment=record, trusted_officer_public_keys=trusted,
                revoked_officers=revoked,
            )


def test_shared_key_custody_denied() -> None:
    record, pins = _valid()
    with pytest.raises(CompanyAppointmentStoreError, match="NOT_INDEPENDENT"):
        SignedCompanyAppointmentStore(
            appointment=record,
            trusted_officer_public_keys={"officer-a":pins["officer-a"],"officer-b":pins["officer-a"]},
            revoked_officers=frozenset(),
        )


def test_wrong_tenant_and_missing_quorum_denied() -> None:
    record, pins = _valid()
    for altered in (
        replace(record, anchor=replace(record.anchor, tenant_id="wrong-tenant")),
        replace(record, officer_signatures=record.officer_signatures[:1]),
    ):
        with pytest.raises(CompanyAppointmentStoreError):
            SignedCompanyAppointmentStore(
                appointment=altered, trusted_officer_public_keys=pins,
                revoked_officers=frozenset(),
            )


# ARTIFACT: tests/unit/test_tenant_ownership_company_appointment_store.py
# VERSION: v1.0.0-SIGNED-COMPANY-APPOINTMENT-CERT
# AUTHORITY BOUNDARY: Pure synthetic key proofs, no real governance appointment.
# TENANT POSTURE: Exact WILSY only.
# FAIL-CLOSED POSTURE: Forged, shared or revoked attestations denied.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
