"""TITLE: Protected applicant custody tenant, encryption and replay contracts.
VERSION: v1.1.1-REQUISITION-BOUND-CUSTODY-CERT
AUTHORITY: WILSY OS Core Governance.
EPITOME: Reject non-tenant reads, plaintext persistence and divergent commands.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_protected_applicant_profile_registry.py
COLLABORATION / OWNERSHIP: Tests protected profile registry in isolation with a
    deterministic KMS protocol double; real KMS/Mongo certifications are separate.
CERTIFICATION / UPDATE DATE: 2026-11-29.
CHANGELOG:
  v1.1.1-REQUISITION-BOUND-CUSTODY-CERT — Aligns separately authorized profile read test with unchanged read signature while enforcing requisition in binding checks.
  v1.1.0-REQUISITION-BOUND-CUSTODY-CERT covers role-scoped PII custody, divergent requisition replay and cross-requisition binding denial.
  v1.0.0-PROTECTED-PROFILE-CONTRACT-CERT — Tenant, replay, custody and KMS
  context unit scenarios for the new encrypted applicant registry.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic names/emails only; no live keys or PII.
TENANT BOUNDARY: Exercises tenant-first predicates and non-disclosure.
AUTHORITY BOUNDARY: Router authentication is outside these registry unit tests.
FINANCIAL AUTHORITY BOUNDARY: No financial execution.
"""
from __future__ import annotations

import hashlib
import json

import pytest

from tools.eos.saas.hr.protected_applicant_profile_registry import (
    ApplicantProfileConflict, ApplicantProfileError, ApplicantProfileNotFound,
    ProtectedApplicantProfileRegistry,
)

TENANT = "sample-tenant-a"
ACTOR = "sample-hr-director"
FIELDS = {
    "legal_given_name": "Test",
    "legal_family_name": "Candidate",
    "contact_email": "test.candidate@example.invalid",
}


class _Collection:
    """In-memory predicate-projection double for caller-transaction unit checks."""

    def __init__(self):
        self.rows = []
        self.indexes = []

    def create_index(self, fields, **kwargs):
        self.indexes.append((fields, kwargs))

    def insert_one(self, row, *, session):
        assert session is not None
        if any(old.get("tenant_id") == row.get("tenant_id") and (
            (
                "profile_reference" in row
                and "idempotency_key" not in row
                and old.get("profile_reference") == row["profile_reference"]
            ) or (
                "idempotency_key" in row
                and old.get("idempotency_key") == row["idempotency_key"]
            )
        ) for old in self.rows):
            raise AssertionError("unexpected duplicate in a serial unit test")
        self.rows.append(dict(row))

    def find_one(self, predicate, *, session):
        assert session is not None
        return next((
            dict(row) for row in self.rows
            if all(row.get(field) == value for field, value in predicate.items())
        ), None)


class _Kms:
    """Deterministic context-bound reversible protocol double, NOT actual encryption."""

    @staticmethod
    def _binding(context):
        return hashlib.sha256(
            json.dumps(context, sort_keys=True).encode("utf-8")
        ).digest()

    def encrypt(self, *, KeyId, Plaintext, EncryptionContext):
        assert KeyId == "alias/wilsy-applicant-profiles-test"
        blob = self._binding(EncryptionContext) + bytes(byte ^ 0xA5 for byte in Plaintext)
        return {"CiphertextBlob": blob}

    def decrypt(self, *, CiphertextBlob, EncryptionContext):
        binding = self._binding(EncryptionContext)
        if not CiphertextBlob.startswith(binding):
            return {"Plaintext": b""}
        return {
            "Plaintext": bytes(byte ^ 0xA5 for byte in CiphertextBlob[len(binding):])
        }


def _registry():
    profiles, events = _Collection(), _Collection()
    ProtectedApplicantProfileRegistry.ensure_indexes(profiles, events)
    return (
        ProtectedApplicantProfileRegistry(
            profiles, events, kms_client=_Kms(),
            kms_key_id="alias/wilsy-applicant-profiles-test",
        ),
        profiles,
        events,
        object(),
    )


def test_profile_creation_exposes_only_reference_and_non_pii_event():
    """Pseudonymous reference and audit data never embed plaintext fields."""
    registry, profiles, events, tx = _registry()
    reference = registry.create_profile(
        tenant_id=TENANT, requisition_id="REQ-A", actor_principal_id=ACTOR,
        idempotency_key="profile-create-1", fields=FIELDS, session=tx,
    )
    assert reference.startswith("applicant-profile://")
    assert len(reference) == len("applicant-profile://") + 32
    registry.verify_reference(
        tenant_id=TENANT, requisition_id="REQ-A", profile_reference=reference, session=tx,
    )
    assert registry.read_profile(
        tenant_id=TENANT, profile_reference=reference, session=tx,
    ) == FIELDS
    assert len(profiles.rows) == len(events.rows) == 1
    assert "legal_given_name" not in profiles.rows[0]
    assert "contact_email" not in profiles.rows[0]
    assert "contact_email" not in events.rows[0]
    assert "test.candidate@example.invalid" not in repr(profiles.rows)
    assert "test.candidate@example.invalid" not in repr(events.rows)
    assert profiles.indexes and events.indexes


def test_exact_replay_returns_same_reference_and_divergence_fails():
    """Same tenant+key+actor+data replays, changed PII rejects without second write."""
    registry, profiles, events, tx = _registry()
    kwargs = {
        "tenant_id": TENANT, "requisition_id": "REQ-A", "actor_principal_id": ACTOR,
        "idempotency_key": "profile-create-2", "fields": FIELDS, "session": tx,
    }
    original = registry.create_profile(**kwargs)
    assert registry.create_profile(**kwargs) == original
    with pytest.raises(ApplicantProfileConflict) as error:
        registry.create_profile(
            **{**kwargs, "fields": {**FIELDS, "legal_given_name": "Altered"}}
        )
    assert error.value.code == "APPLICANT_PROFILE_DIVERGENT_REPLAY"
    with pytest.raises(ApplicantProfileConflict):
        registry.create_profile(**{**kwargs, "actor_principal_id": "other-actor"})
    with pytest.raises(ApplicantProfileConflict):
        registry.create_profile(**{**kwargs, "requisition_id": "REQ-OTHER"})
    assert len(profiles.rows) == len(events.rows) == 1


def test_cross_tenant_reference_is_indistinguishable_from_absence():
    """Cross-tenant custody never resolves as a valid applicant."""
    registry, _, _, tx = _registry()
    reference = registry.create_profile(
        tenant_id=TENANT, requisition_id="REQ-A", actor_principal_id=ACTOR,
        idempotency_key="profile-create-3", fields=FIELDS, session=tx,
    )
    with pytest.raises(ApplicantProfileNotFound) as error:
        registry.verify_reference(
            tenant_id="sample-tenant-b", requisition_id="REQ-A", profile_reference=reference, session=tx,
        )
    assert error.value.code == "APPLICANT_PROFILE_NOT_FOUND"
    with pytest.raises(ApplicantProfileNotFound):
        registry.verify_reference(
            tenant_id=TENANT, requisition_id="REQ-OTHER",
            profile_reference=reference, session=tx,
        )
    with pytest.raises(ApplicantProfileNotFound):
        registry.read_profile(
            tenant_id="sample-tenant-b", profile_reference=reference, session=tx,
        )


def test_invalid_identity_and_unavailable_dependencies_fail_closed():
    """Reject free-form references, malformed fields, missing KMS and no transaction."""
    registry, profiles, events, tx = _registry()
    with pytest.raises(ApplicantProfileError):
        registry.verify_reference(
            tenant_id=TENANT, requisition_id="REQ-A", profile_reference="user-supplied-id", session=tx,
        )
    with pytest.raises(ApplicantProfileError):
        registry.create_profile(
            tenant_id=TENANT, requisition_id="REQ-A", actor_principal_id=ACTOR,
            idempotency_key="invalid", fields={**FIELDS, "raw_document": "sensitive"}, session=tx,
        )
    with pytest.raises(ApplicantProfileError):
        registry.create_profile(
            tenant_id=TENANT, requisition_id="REQ-A", actor_principal_id=ACTOR,
            idempotency_key="no-transaction", fields=FIELDS, session=None,
        )
    with pytest.raises(ApplicantProfileError):
        ProtectedApplicantProfileRegistry(
            profiles, events, kms_client=None, kms_key_id="missing",
        )


# ARTIFACT: tests/unit/test_protected_applicant_profile_registry.py
# VERSION: v1.1.1-REQUISITION-BOUND-CUSTODY-CERT
# AUTHORITY BOUNDARY: Isolated registry tests only, no authenticated HTTP claims.
# TENANT POSTURE: Exact-tenant non-disclosure and replay tests.
# FAIL-CLOSED POSTURE: Invalid scopes, PII fields, missing KMS and transaction reject.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
