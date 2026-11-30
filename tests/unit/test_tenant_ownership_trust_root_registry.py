"""Governed trust-root certification, including canonical solo-Founder recovery.

TITLE: WILSY EOS Owner Trust Root Registry Certification
VERSION: v1.2.0-READ-ONLY-RUNTIME-CERTIFICATION
AUTHORITY: Isolated trust-root registry test only; no production IAM access.
EPITOME: Verify exact pinned one-human recovery while all other root scopes
retain two-person quorum, external verification and non-self-issued roots.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_tenant_ownership_trust_root_registry.py
COLLABORATION / OWNERSHIP: WILSY Core Engineering
CERTIFICATION / UPDATE DATE: 2026-11-30
CHANGELOG: v1.2.0-READ-ONLY-RUNTIME-CERTIFICATION adds explicit read-only
runtime construction and denies every enrollment/index/revocation write.
HISTORICAL CHANGELOG: v1.1.0-SOLO-FOUNDER-GOVERNANCE-CERTIFICATION asserts precise Founder
mandate exception, mismatched mandate denial, issuer exclusion, verifier denial.
COMPLIANCE: POPIA section 19, GDPR article 32, ISO 27001.
SECURITY / PRIVACY POSTURE: Fixture records only, no live credentials.
TENANT BOUNDARY: Exact WILSY document decision; no other tenant extension.
AUTHORITY BOUNDARY: Mock verifier is NOT legal or IAM authority.
FINANCIAL AUTHORITY BOUNDARY: No payment authority; Kennel EOS exclusively.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

import pytest

from tools.eos.auth.tenant_ownership_trust_root_registry import (
    GovernedTrustRootRegistry,
    TrustRootEnrollmentRequest,
    TrustRootError,
    RECOVERY_SCOPE, SOLO_FOUNDER_RECOVERY_DECISION, SOLO_FOUNDER_MANDATE_SHA256,
    SOLO_FOUNDER_TENANT,
    VerifiedTrustRootEnrollment,
)


class Session:
    def in_transaction(self) -> bool:
        return True


class Collection:
    def __init__(self) -> None:
        self.rows: list[dict[str, Any]] = []

    def create_index(self, *args: Any, **kwargs: Any) -> None:
        return None

    def find_one(self, query: dict[str, Any], **kwargs: Any) -> dict[str, Any] | None:
        rows = [row for row in self.rows if all(row.get(k) == v for k, v in query.items() if not isinstance(v, dict))]
        if "valid_from" in query:
            rows = [row for row in rows if row["valid_from"] <= query["valid_from"]["$lte"] and row["valid_until"] > query["valid_until"]["$gt"]]
        return max(rows, key=lambda row: row.get("revision", 0), default=None)

    def insert_one(self, document: dict[str, Any], **kwargs: Any) -> None:
        self.rows.append(dict(document))


class Database:
    def __init__(self) -> None:
        self.collections: dict[str, Collection] = {}

    def __getitem__(self, name: str) -> Collection:
        return self.collections.setdefault(name, Collection())


class Verifier:
    def verify(self, request: TrustRootEnrollmentRequest) -> VerifiedTrustRootEnrollment:
        return VerifiedTrustRootEnrollment(
            request=request, verified_at=datetime.now(timezone.utc),
            governance_verifier_id="governance-verifier",
            governance_verifier_version="1.0",
            governance_proof_fingerprint="proof-fingerprint",
        )


def request(**changes: Any) -> TrustRootEnrollmentRequest:
    now = datetime(2026, 11, 2, tzinfo=timezone.utc)
    values: dict[str, Any] = {
        "trust_root_reference": "root-1", "fingerprint": "sha3-root",
        "jurisdiction": "ZA", "authority_scope": "TENANT_OWNERSHIP_ISSUER",
        "issuer_identity": "independent-issuer", "key_id": "key-1", "key_revision": 1,
        "valid_from": now, "valid_until": now + timedelta(days=365),
        "governance_decision_reference": "decision-1",
        "governance_decision_fingerprint": "decision-fp",
        "approver_subjects": ("governor-a", "governor-b"), "required_approvals": 2,
    }
    values.update(changes)
    return TrustRootEnrollmentRequest(**values)


def test_enrollment_requires_caller_owned_transaction() -> None:
    registry = GovernedTrustRootRegistry(Database(), Verifier())
    with pytest.raises(Exception, match="ACTIVE_TRANSACTION_REQUIRED"):
        registry.enroll(request(), session=None)


def test_enrollment_requires_independent_governance_quorum() -> None:
    registry = GovernedTrustRootRegistry(Database(), Verifier())
    with pytest.raises(TrustRootError, match="INDEPENDENT_GOVERNANCE_QUORUM_REQUIRED"):
        registry.enroll(request(required_approvals=1), session=Session())


def test_issuer_cannot_approve_own_trust_root() -> None:
    registry = GovernedTrustRootRegistry(Database(), Verifier())
    with pytest.raises(TrustRootError, match="ISSUER_CANNOT_APPROVE_OWN_TRUST_ROOT"):
        registry.enroll(
            request(approver_subjects=("independent-issuer", "governor-b")),
            session=Session(),
        )


def test_only_governance_verifier_result_can_be_enrolled() -> None:
    class Deny:
        def verify(self, request: TrustRootEnrollmentRequest) -> object:
            return object()

    registry = GovernedTrustRootRegistry(Database(), Deny())  # type: ignore[arg-type]
    with pytest.raises(TrustRootError, match="GOVERNANCE_VERIFICATION_RESULT_INVALID"):
        registry.enroll(request(), session=Session())


def test_valid_governed_enrollment_is_persisted_and_current() -> None:
    database = Database()
    registry = GovernedTrustRootRegistry(database, Verifier())
    record = registry.enroll(request(), session=Session())
    assert record.revision == 1
    assert record.approver_subjects == ("governor-a", "governor-b")
    current = registry.current(
        "root-1", at=record.enrolled_at + timedelta(days=1), session=Session()
    )
    assert current == record
    assert len(database["tenant_ownership_trust_root_events"].rows) == 1


def test_wrong_scope_and_duplicate_approvers_are_denied() -> None:
    registry = GovernedTrustRootRegistry(Database(), Verifier())
    with pytest.raises(TrustRootError, match="TRUST_ROOT_SCOPE_INVALID"):
        registry.enroll(request(authority_scope="TENANT_ADMIN"), session=Session())
    with pytest.raises(TrustRootError, match="INDEPENDENT_GOVERNANCE_APPROVALS_INSUFFICIENT"):
        registry.enroll(
            request(approver_subjects=("governor-a", "governor-a")),
            session=Session(),
        )


def test_exact_solo_founder_mandate_admits_one_human_only_after_verification() -> None:
    database = Database()
    registry = GovernedTrustRootRegistry(database, Verifier())
    receipt = registry.enroll(
        request(
            trust_root_reference=SOLO_FOUNDER_TENANT + ":recovery-root-v1",
            authority_scope=RECOVERY_SCOPE,
            governance_decision_reference=SOLO_FOUNDER_RECOVERY_DECISION,
            governance_decision_fingerprint=SOLO_FOUNDER_MANDATE_SHA256,
            issuer_identity="separate-custodied-recovery-issuer",
            approver_subjects=("authenticated-founder",),
            required_approvals=1,
        ),
        session=Session(),
    )
    assert receipt.required_approvals == 1
    assert receipt.approver_subjects == ("authenticated-founder",)
    assert receipt.governance_verifier_id == "governance-verifier"
    assert len(database["tenant_ownership_governed_trust_roots"].rows) == 1
    assert len(database["tenant_ownership_trust_root_events"].rows) == 1


@pytest.mark.parametrize("changes", [
    {"authority_scope": "TENANT_OWNERSHIP_ISSUER"},
    {"governance_decision_reference": "other-decision"},
    {"governance_decision_fingerprint": "wrong-document-sha"},
])
def test_one_human_without_exact_recovery_mandate_is_denied(
    changes: dict[str, str],
) -> None:
    registry = GovernedTrustRootRegistry(Database(), Verifier())
    kwargs = {
        "trust_root_reference": SOLO_FOUNDER_TENANT + ":recovery-root-v1",
        "authority_scope": RECOVERY_SCOPE,
        "governance_decision_reference": SOLO_FOUNDER_RECOVERY_DECISION,
        "governance_decision_fingerprint": SOLO_FOUNDER_MANDATE_SHA256,
        "approver_subjects": ("authenticated-founder",),
        "required_approvals": 1,
    }
    kwargs.update(changes)
    with pytest.raises(TrustRootError, match="INDEPENDENT_GOVERNANCE_QUORUM_REQUIRED"):
        registry.enroll(request(**kwargs), session=Session())


def test_solo_founder_cannot_enroll_other_tenants_root() -> None:
    registry = GovernedTrustRootRegistry(Database(), Verifier())
    with pytest.raises(TrustRootError, match="SOLO_FOUNDER_TENANT_BOUND_ROOT_REQUIRED"):
        registry.enroll(
            request(
                trust_root_reference="OTHER-TENANT:recovery-root",
                authority_scope=RECOVERY_SCOPE,
                governance_decision_reference=SOLO_FOUNDER_RECOVERY_DECISION,
                governance_decision_fingerprint=SOLO_FOUNDER_MANDATE_SHA256,
                approver_subjects=("authenticated-founder",),
                required_approvals=1,
            ), session=Session(),
        )


def test_one_human_founder_cannot_approve_self_issued_root() -> None:
    registry = GovernedTrustRootRegistry(Database(), Verifier())
    with pytest.raises(TrustRootError, match="ISSUER_CANNOT_APPROVE_OWN_TRUST_ROOT"):
        registry.enroll(
            request(
                trust_root_reference=SOLO_FOUNDER_TENANT + ":recovery-root-v1",
                authority_scope=RECOVERY_SCOPE,
                governance_decision_reference=SOLO_FOUNDER_RECOVERY_DECISION,
                governance_decision_fingerprint=SOLO_FOUNDER_MANDATE_SHA256,
                issuer_identity="authenticated-founder",
                approver_subjects=("authenticated-founder",),
                required_approvals=1,
            ),
            session=Session(),
        )


def test_solo_founder_requires_genuine_governance_verifier_receipt() -> None:
    class Deny:
        def verify(self, request: TrustRootEnrollmentRequest) -> object:
            return None

    db = Database()
    registry = GovernedTrustRootRegistry(db, Deny())  # type: ignore[arg-type]
    with pytest.raises(TrustRootError, match="GOVERNANCE_VERIFICATION_RESULT_INVALID"):
        registry.enroll(
            request(
                trust_root_reference=SOLO_FOUNDER_TENANT + ":recovery-root-v1",
                authority_scope=RECOVERY_SCOPE,
                governance_decision_reference=SOLO_FOUNDER_RECOVERY_DECISION,
                governance_decision_fingerprint=SOLO_FOUNDER_MANDATE_SHA256,
                approver_subjects=("authenticated-founder",),
                required_approvals=1,
            ),
            session=Session(),
        )
    assert not db["tenant_ownership_governed_trust_roots"].rows


def test_read_only_runtime_requires_explicit_mode_and_cannot_enroll_or_provision() -> None:
    """Runtime may inspect real roots while no enrollment verifier exists."""
    with pytest.raises(TrustRootError, match="DEPENDENCIES_REQUIRED"):
        GovernedTrustRootRegistry(Database(), None)
    registry = GovernedTrustRootRegistry(Database(), None, read_only=True)
    assert registry.current("root-1", at=datetime.now(timezone.utc), session=Session()) is None
    with pytest.raises(TrustRootError, match="READ_ONLY_RUNTIME"):
        registry.ensure_indexes()
    with pytest.raises(TrustRootError, match="ENROLLMENT_VERIFIER_UNAVAILABLE"):
        registry.enroll(request(), session=Session())
    with pytest.raises(TrustRootError, match="READ_ONLY_RUNTIME"):
        registry.prepare_revocation(None)  # type: ignore[arg-type]
    with pytest.raises(TrustRootError, match="READ_ONLY_RUNTIME"):
        registry.revoke(None, session=Session())  # type: ignore[arg-type]


# ARTIFACT: WILSY EOS Owner Trust Root Registry Certification
# VERSION: v1.2.0-READ-ONLY-RUNTIME-CERTIFICATION
# AUTHORITY BOUNDARY: Fakes never substitute for deployed governance verification.
# TENANT POSTURE: Exact canonical WILSY mandate only.
# FAIL-CLOSED POSTURE: Other roots deny one-human enrollment.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
