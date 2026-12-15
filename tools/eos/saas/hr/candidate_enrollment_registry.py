"""TITLE: WILSY EOS governed candidate enrollment writer.
VERSION: v1.3.0-CANDIDATE-REVIEW-EVIDENCE
CHANGELOG: v1.3.0-CANDIDATE-REVIEW-EVIDENCE Includes the independent decision reason in the sealed event only.
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Persist independent candidate enrollment decisions for Interviews and Offers.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/candidate_enrollment_registry.py
COLLABORATION / OWNERSHIP: CandidatePortalSessionAdmission and authenticated IAM controllers.
CERTIFICATION / UPDATE DATE: 2026-12-15.
CHANGELOG: v1.3.0-CANDIDATE-REVIEW-EVIDENCE exposes stable conflict codes for HTTP translation without changing tenant or lifecycle authority.
HISTORICAL CHANGELOG: v1.2.2-ENFORCE-TRUSTED-POLICY-BOUND enforces the caller-resolved trusted tenant-policy upper bound for both initial approval and renewal; removes the residual fixed 90-day renewal ceiling and closes the missing approval parameter.
HISTORICAL CHANGELOG: v1.2.0-REJECT-RENEW-LIFECYCLE adds independent rejection and renewal methods.
HISTORICAL CHANGELOG: v1.1.0-ENROLLMENT-LIFECYCLE adds exact readback and revocation, explicit bounded validity, and durable replay for identical proposals.
HISTORICAL CHANGELOG: v1.0.0-CANDIDATE-ENROLLMENT adds transaction-bound proposal and approval.
COMPLIANCE: AGENTS.md; POPIA section 19.
SECURITY / PRIVACY POSTURE: No credentials, raw identity evidence or delivery claims.
TENANT BOUNDARY: Exact tenant, candidate and principal.
AUTHORITY BOUNDARY: Trusted controller must independently authorize maker and checker
    and verify identity evidence and candidate-only IAM before invoking commands.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from datetime import datetime, timezone
import re
from hashlib import sha3_512
import json

from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError
from tools.eos.saas.hr.offer_candidate_session_admission import CandidatePortalSessionAdmission


class CandidateEnrollmentConflict(RuntimeError):
    """Stable enrollment conflict without protected identity information."""

    def __init__(self, code):
        self.code = code
        super().__init__(code)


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

    def _event(self, row, actor, action, session, *, reason=None):
        payload = {key: row[key] for key in (
            "tenant_id", "candidate_id", "principal_id", "revision",
            "subject_binding_sha3_512", "enrollment_evidence_sha3_512")}
        for key in ("state", "approval_state", "valid_from", "valid_until", "revoked_at", "revocation_reason", "rejected_at", "renewed_at", "renewed_by_principal_id"):
            if key in row:
                value = row[key]
                payload[key] = value.astimezone(timezone.utc).isoformat() if isinstance(value, datetime) and value.tzinfo is not None else value.replace(tzinfo=timezone.utc).isoformat() if isinstance(value, datetime) else value
        if reason is not None:
            if not isinstance(reason,str) or not 12 <= len(reason.strip()) <= 1000:
                raise CandidateEnrollmentConflict("CANDIDATE_ENROLLMENT_DECISION_REASON_INVALID")
            payload["decision_reason"] = reason.strip()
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
        existing = self.current.find_one({"tenant_id": tenant_id, "candidate_id": candidate_id}, session=session)
        if existing is not None:
            if all(existing.get(k) == row[k] for k in (
                "principal_id", "enrolled_by_principal_id", "subject_binding_sha3_512",
                "enrollment_evidence_sha3_512", "state", "approval_state", "revision"
            )):
                return {k: v for k, v in existing.items() if k != "_id"}
            raise CandidateEnrollmentConflict("CANDIDATE_ENROLLMENT_ALREADY_EXISTS")
        try:
            self.current.insert_one(dict(row), session=session)
            self._event(row, actor_id, "PROPOSE", session)
        except DuplicateKeyError as error:
            raise CandidateEnrollmentConflict("CANDIDATE_ENROLLMENT_ALREADY_EXISTS") from error
        return row

    def approve(self, *, tenant_id, candidate_id, principal_id, actor_id,
                expected_revision, verified_subject_binding_sha3_512,
                verified_enrollment_evidence_sha3_512, valid_until,
                policy_max_valid_until, session, reason=None):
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
        if (not isinstance(valid_until, datetime) or valid_until.utcoffset() is None
            or not isinstance(policy_max_valid_until, datetime)
            or policy_max_valid_until.utcoffset() is None
            or not now < valid_until <= policy_max_valid_until):
            raise CandidateEnrollmentConflict("CANDIDATE_ENROLLMENT_VALIDITY_INVALID")
        row = self.current.find_one_and_update(query, {"$set": {
            "state": "ACTIVE", "approval_state": "APPROVED",
            "approved_by_principal_id": actor_id, "valid_from": now,
            "valid_until": valid_until.astimezone(timezone.utc)}, "$inc": {"revision": 1}},
            return_document=ReturnDocument.AFTER, session=session)
        if row is None:
            raise CandidateEnrollmentConflict("CANDIDATE_ENROLLMENT_APPROVAL_CONFLICT")
        self._event(row, actor_id, "APPROVE", session, reason=reason)
        return {key: value for key, value in row.items() if key != "_id"}

    def get(self, *, tenant_id, candidate_id, principal_id, actor_id, session):
        """Read only exact enrollment after independent controller authorization."""
        scope = self._scope(tenant_id, candidate_id, principal_id, actor_id, session)
        row = self.current.find_one(scope, session=session)
        if row is None:
            raise CandidateEnrollmentConflict("CANDIDATE_ENROLLMENT_NOT_FOUND")
        return {k: v for k, v in row.items() if k != "_id"}

    def revoke(self, *, tenant_id, candidate_id, principal_id, actor_id,
               expected_revision, reason=None, session):
        """Revoke current portal admission; caller independently authorizes revocation."""
        scope = self._scope(tenant_id, candidate_id, principal_id, actor_id, session)
        if type(expected_revision) is not int or expected_revision < 1:
            raise CandidateEnrollmentConflict("CANDIDATE_ENROLLMENT_REVISION_INVALID")
        if reason is not None and (not isinstance(reason, str) or not 12 <= len(reason.strip()) <= 1000):
            raise CandidateEnrollmentConflict("CANDIDATE_ENROLLMENT_REVOCATION_REASON_INVALID")
        row = self.current.find_one_and_update(
            {**scope, "revision": expected_revision,
             "state": {"$in": ["PENDING", "ACTIVE"]}, "revoked_at": None},
            {"$set": {"state": "REVOKED", "revoked_at": datetime.now(timezone.utc),
                      "revoked_by_principal_id": actor_id,
                      "revocation_reason": reason.strip() if isinstance(reason, str) else None}, "$inc": {"revision": 1}},
            return_document=ReturnDocument.AFTER, session=session)
        if row is None:
            raise CandidateEnrollmentConflict("CANDIDATE_ENROLLMENT_REVOCATION_CONFLICT")
        self._event(row, actor_id, "REVOKE", session)
        return {k: v for k, v in row.items() if k != "_id"}

    def reject(self, *, tenant_id, candidate_id, principal_id, actor_id,
               expected_revision, session, reason=None):
        """Reject an exact pending proposal through an independent checker."""
        scope = self._scope(tenant_id, candidate_id, principal_id, actor_id, session)
        if type(expected_revision) is not int or expected_revision != 1:
            raise CandidateEnrollmentConflict("CANDIDATE_ENROLLMENT_REVISION_INVALID")
        row = self.current.find_one_and_update(
            {**scope, "revision": expected_revision, "state": "PENDING",
             "approval_state": "PENDING", "role": "CANDIDATE",
             "enrolled_by_principal_id": {"$nin": [actor_id, None]},
             "revoked_at": None},
            {"$set": {"state": "REJECTED", "approval_state": "REJECTED",
                      "rejected_by_principal_id": actor_id,
                      "rejected_at": datetime.now(timezone.utc)}, "$inc": {"revision": 1}},
            return_document=ReturnDocument.AFTER, session=session)
        if row is None:
            raise CandidateEnrollmentConflict("CANDIDATE_ENROLLMENT_REJECTION_CONFLICT")
        self._event(row, actor_id, "REJECT", session, reason=reason)
        return {key: value for key, value in row.items() if key != "_id"}

    def renew(self, *, tenant_id, candidate_id, principal_id, actor_id,
              expected_revision, valid_until, policy_max_valid_until, session):
        """Renew only within a separately resolved, trusted tenant policy window.

        The HTTP controller must load policy_max_valid_until from the canonical
        tenant policy authority in the same transaction. It must never accept
        this boundary from browser input. The registry deliberately embeds no
        default renewal duration because the governing policy has not been
        approved in this artifact.
        """
        scope = self._scope(tenant_id, candidate_id, principal_id, actor_id, session)
        if type(expected_revision) is not int or expected_revision < 2:
            raise CandidateEnrollmentConflict("CANDIDATE_ENROLLMENT_REVISION_INVALID")
        now = datetime.now(timezone.utc)
        if (not isinstance(valid_until, datetime) or valid_until.utcoffset() is None
            or not isinstance(policy_max_valid_until, datetime)
            or policy_max_valid_until.utcoffset() is None
            or not now < valid_until <= policy_max_valid_until):
            raise CandidateEnrollmentConflict("CANDIDATE_ENROLLMENT_VALIDITY_INVALID")
        row = self.current.find_one_and_update(
            {**scope, "revision": expected_revision, "state": "ACTIVE",
             "approval_state": "APPROVED", "role": "CANDIDATE",
             "approved_by_principal_id": {"$nin": [actor_id, None]},
             "enrolled_by_principal_id": {"$nin": [actor_id, None]},
             "valid_until": {"$gt": now}, "revoked_at": None},
            {"$set": {"valid_from": now, "valid_until": valid_until.astimezone(timezone.utc),
                      "renewed_by_principal_id": actor_id, "renewed_at": now},
             "$inc": {"revision": 1}},
            return_document=ReturnDocument.AFTER, session=session)
        if row is None:
            raise CandidateEnrollmentConflict("CANDIDATE_ENROLLMENT_RENEWAL_CONFLICT")
        # PyMongo commonly decodes BSON UTC dates as naive datetimes. Normalize
        # the returned contract to explicit UTC and keep audit timestamps unambiguous.
        for field in ("valid_from", "valid_until", "renewed_at"):
            if isinstance(row.get(field), datetime):
                value = row[field]
                row[field] = value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)
        self._event(row, actor_id, "RENEW", session)
        return {key: value for key, value in row.items() if key != "_id"}


# ARTIFACT: tools/eos/saas/hr/candidate_enrollment_registry.py
# VERSION: v1.3.0-CANDIDATE-REVIEW-EVIDENCE
# AUTHORITY BOUNDARY: Internal transaction service; controller authorization mandatory.
# TENANT POSTURE: Exact scoped compare-and-swap and unique candidate.
# FAIL-CLOSED POSTURE: No self-approval, no credentials or delivery inference.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
