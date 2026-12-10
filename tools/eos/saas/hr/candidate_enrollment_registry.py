"""TITLE: WILSY EOS governed candidate enrollment writer.
VERSION: v1.0.0-CANDIDATE-ENROLLMENT
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Persist independent candidate enrollment decisions for Interviews and Offers.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/candidate_enrollment_registry.py
COLLABORATION / OWNERSHIP: CandidatePortalSessionAdmission and authenticated IAM controllers.
CERTIFICATION / UPDATE DATE: 2026-12-10.
CHANGELOG: v1.0.0-CANDIDATE-ENROLLMENT adds transaction-bound proposal and approval.
COMPLIANCE: AGENTS.md; POPIA section 19.
SECURITY / PRIVACY POSTURE: No credentials, raw identity evidence or delivery claims.
TENANT BOUNDARY: Exact tenant, candidate and principal.
AUTHORITY BOUNDARY: Trusted controller must independently authorize maker and checker
    and verify identity evidence and candidate-only IAM before invoking commands.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from datetime import datetime, timezone, timedelta
import re
from hashlib import sha3_512
import json

from pymongo.errors import DuplicateKeyError
from tools.eos.saas.hr.offer_candidate_session_admission import CandidatePortalSessionAdmission


class CandidateEnrollmentConflict(RuntimeError):
    """Stable enrollment conflict without protected identity information."""


def _identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,179}", value):
        raise CandidateEnrollmentConflict("CANDIDATE_ENROLLMENT_IDENTIFIER_INVALID")
    return value


def _digest(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{128}", value):
        raise CandidateEnrollmentConflict("CANDIDATE_ENROLLMENT_EVIDENCE_INVALID")
    return value


class CandidateEnrollmentRegistry:
    """Write the canonical admission collection, not a second identity registry.

    Internal service only. Controllers must verify current tenant IAM, evidence
    and candidate principal binding independently. Caller owns the Mongo
    transaction. No identity creation, activation, consent or delivery occurs here.
    """

    COLLECTION = CandidatePortalSessionAdmission.COLLECTION
    EVENTS = "hr_candidate_portal_enrollment_events"

    def __init__(self, current, events):
        if current is None or events is None:
            raise CandidateEnrollmentConflict("CANDIDATE_ENROLLMENT_SOURCE_UNAVAILABLE")
        self.current = current
        self.events = events

    @staticmethod
    def ensure_indexes(current, events):
        """Enforce one enrollment per tenant/candidate and one event per revision."""
        CandidatePortalSessionAdmission.ensure_indexes(current)
        current.create_index([("tenant_id", 1), ("candidate_id", 1)], unique=True,
                             name="uq_candidate_enrollment_subject")
        events.create_index([("tenant_id", 1), ("candidate_id", 1), ("revision", 1)],
                            unique=True, name="uq_candidate_enrollment_revision")

    @staticmethod
    def _scope(tenant_id, candidate_id, principal_id, actor_id, session):
        if session is None or not session.in_transaction:
            raise CandidateEnrollmentConflict("CANDIDATE_ENROLLMENT_TRANSACTION_REQUIRED")
        scope = {"tenant_id": _identifier(tenant_id), "candidate_id": _identifier(candidate_id),
                 "principal_id": _identifier(principal_id)}
        if _identifier(actor_id) == principal_id:
            raise CandidateEnrollmentConflict("CANDIDATE_ENROLLMENT_SELF_AUTHORITY")
        return scope

    def _event(self, row, actor, action, session):
        payload = {key: row[key] for key in (
            "tenant_id", "candidate_id", "principal_id", "revision",
            "subject_binding_sha3_512", "enrollment_evidence_sha3_512")}
        payload.update(actor_principal_id=actor, action=action)
        self.events.insert_one({**payload, "occurred_at": datetime.now(timezone.utc),
            "fingerprint": sha3_512(json.dumps(payload, sort_keys=True,
                separators=(",", ":")).encode()).hexdigest()}, session=session)

    def propose(self, *, tenant_id, candidate_id, principal_id, actor_id,
                subject_binding_sha3_512, enrollment_evidence_sha3_512, session):
        """Persist a non-admissible proposal from a separately authorized maker."""
        scope = self._scope(tenant_id, candidate_id, principal_id, actor_id, session)
        row = {**scope, "role": "CANDIDATE", "state": "PENDING",
               "approval_state": "PENDING", "revision": 1,
               "subject_binding_sha3_512": _digest(subject_binding_sha3_512),
               "enrollment_evidence_sha3_512": _digest(enrollment_evidence_sha3_512),
               "enrolled_by_principal_id": actor_id, "revoked_at": None,
               "created_at": datetime.now(timezone.utc)}
        try:
            self.current.insert_one(dict(row), session=session)
            self._event(row, actor_id, "PROPOSE", session)
        except DuplicateKeyError as error:
            raise CandidateEnrollmentConflict("CANDIDATE_ENROLLMENT_ALREADY_EXISTS") from error
        return row

    def approve(self, *, tenant_id, candidate_id, principal_id, actor_id,
                expected_revision, verified_subject_binding_sha3_512,
                verified_enrollment_evidence_sha3_512, session):
        """Approve only the exact independently reverified pending proposal."""
        scope = self._scope(tenant_id, candidate_id, principal_id, actor_id, session)
        if type(expected_revision) is not int or expected_revision != 1:
            raise CandidateEnrollmentConflict("CANDIDATE_ENROLLMENT_REVISION_INVALID")
        query = {**scope, "revision": expected_revision, "state": "PENDING",
                 "approval_state": "PENDING", "role": "CANDIDATE",
                 "subject_binding_sha3_512": _digest(verified_subject_binding_sha3_512),
                 "enrollment_evidence_sha3_512": _digest(verified_enrollment_evidence_sha3_512),
                 "enrolled_by_principal_id": {"$nin": [actor_id, principal_id, None]},
                 "revoked_at": None}
        now = datetime.now(timezone.utc)
        row = self.current.find_one_and_update(query, {"$set": {
            "state": "ACTIVE", "approval_state": "APPROVED",
            "approved_by_principal_id": actor_id, "valid_from": now,
            "valid_until": now + timedelta(days=90)}, "$inc": {"revision": 1}},
            return_document=True, session=session)
        if row is None:
            raise CandidateEnrollmentConflict("CANDIDATE_ENROLLMENT_APPROVAL_CONFLICT")
        self._event(row, actor_id, "APPROVE", session)
        return {key: value for key, value in row.items() if key != "_id"}


# ARTIFACT: tools/eos/saas/hr/candidate_enrollment_registry.py
# VERSION: v1.0.0-CANDIDATE-ENROLLMENT
# AUTHORITY BOUNDARY: Internal transaction service; controller authorization mandatory.
# TENANT POSTURE: Exact scoped compare-and-swap and unique candidate.
# FAIL-CLOSED POSTURE: No self-approval, no credentials or delivery inference.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
