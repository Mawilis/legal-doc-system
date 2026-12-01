"""TITLE: WILSY EOS HR18 candidate-only authenticated portal session admission.
VERSION: v1.1.0-CANDIDATE-CAPACITY-SESSION-LOCK
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Admit exact current EOS candidate principal to protected offer portal using independently approved source-bound enrollment custody.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/offer_candidate_session_admission.py
COLLABORATION / OWNERSHIP: EOS get_current_identity, candidate enrollment authority, independent identity trust and portal document-review service.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.1.0-CANDIDATE-CAPACITY-SESSION-LOCK requires EOS global session's selected CANDIDATE role, candidate workspace and positive current capacity/membership revisions; blocks Owner/HR session reuse.\nHISTORICAL CHANGELOG: v1.0.0-CANDIDATE-PRINCIPAL-ENROLLMENT-ADMISSION adds exact candidate enrollment, revocation and maker-checker admission.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
SECURITY / PRIVACY POSTURE: No bearer material or personally identifying documents persisted; session reference is a server-authenticated currentness proof and never stored in the enrollment record.
TENANT BOUNDARY: Candidate enrollment is unique per tenant, candidate and principal; foreign tenant and HR/Owner role are not candidate authority.
AUTHORITY BOUNDARY: Enrollment writes must be separate EOS maker-checker governance; this module cannot create grants, verify tokens, or approve its own enrollment.
FINANCIAL AUTHORITY BOUNDARY: No financial execution.
"""

from __future__ import annotations

from datetime import datetime, timezone
import re
from typing import Any, Mapping

from pymongo import ASCENDING

from tools.eos.auth.identity import SovereignIdentity
from tools.eos.auth.principal_status import PrincipalStatus


class CandidatePortalSessionError(PermissionError):
    """Uniform candidate-only session rejection without tenant enumeration."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


class CandidatePortalSessionAdmission:
    """Read independently enrolled candidate identity; never assign candidate authority.

    A controller MUST call EOS's current authenticated identity dependency
    rather than constructing or trusting a client-provided SovereignIdentity.
    The approval source is an EOS-only, separately maker-checked enrollment
    registry: this service is a read-only admission adapter and never writes it.
    """

    COLLECTION = "hr_offer_candidate_portal_session_enrollments"

    def __init__(self, collection: Any) -> None:
        if collection is None:
            raise CandidatePortalSessionError("HR18_CANDIDATE_ENROLLMENT_UNAVAILABLE")
        self.current = collection

    @staticmethod
    def ensure_indexes(collection: Any) -> None:
        """Enforce candidate/principal uniqueness and bound exact-tenant lookups."""
        collection.create_index(
            [("tenant_id", ASCENDING), ("candidate_id", ASCENDING),
             ("principal_id", ASCENDING)],
            unique=True, name="hr18_candidate_enrollment_unique",
        )
        collection.create_index(
            [("tenant_id", ASCENDING), ("principal_id", ASCENDING),
             ("state", ASCENDING), ("valid_until", ASCENDING)],
            name="hr18_candidate_principal_admission",
        )

    def authorize(
        self, *, identity: SovereignIdentity, tenant_id: str,
        candidate_id: str, expected_subject_binding_sha3_512: str,
        now: datetime, session: Any,
    ) -> dict[str, str]:
        """Authorize read-only portal use against exact current candidate enrollment.

        An authenticated EOS session alone is insufficient. The independently
        approved enrollment record must match tenant, candidate, principal and
        opaque identity-subject digest; its approval cannot be self-issued and
        must be current and unrevoked. A valid session cannot inherit Owner,
        HR Director or HR Manager authority from the same principal.
        """
        if session is None:
            raise CandidatePortalSessionError("HR18_CANDIDATE_TRANSACTION_REQUIRED")
        if (not isinstance(identity, SovereignIdentity)
            or identity.status != PrincipalStatus.ACTIVE
            or identity.principal_scope != "GLOBAL"
            or identity.tenant_id != tenant_id
            or identity.roles != ["CANDIDATE"]
            or identity.workspace_id != "CANDIDATE_PORTAL"
            or type(identity.membership_revision) is not int
            or identity.membership_revision < 1
            or type(identity.capacity_revision) is not int
            or identity.capacity_revision < 1
            or not isinstance(identity.session_reference, str)
            or not identity.session_reference.strip()
            or not isinstance(identity.identity_id, str)
            or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,179}", identity.identity_id)):
            raise CandidatePortalSessionError("HR18_CANDIDATE_AUTHENTICATED_SESSION_REQUIRED")
        if (not isinstance(tenant_id, str)
            or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,179}", tenant_id)
            or not isinstance(candidate_id, str)
            or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,179}", candidate_id)
            or not isinstance(expected_subject_binding_sha3_512, str)
            or not re.fullmatch(r"[0-9a-f]{128}", expected_subject_binding_sha3_512)):
            raise CandidatePortalSessionError("HR18_CANDIDATE_SOURCE_INVALID")
        if not isinstance(now, datetime) or now.tzinfo is None or now.utcoffset() is None:
            raise CandidatePortalSessionError("HR18_CANDIDATE_CLOCK_INVALID")
        record = self.current.find_one(
            {"tenant_id": tenant_id, "candidate_id": candidate_id,
             "principal_id": identity.identity_id, "role": "CANDIDATE",
             "state": "ACTIVE", "revoked_at": None,
             "subject_binding_sha3_512": expected_subject_binding_sha3_512,
             "valid_from": {"$lte": now.astimezone(timezone.utc)},
             "valid_until": {"$gt": now.astimezone(timezone.utc)}},
            session=session,
        )
        if not isinstance(record, Mapping):
            raise CandidatePortalSessionError("HR18_CANDIDATE_ENROLLMENT_NOT_ADMITTED")
        approved_by = record.get("approved_by_principal_id")
        enrolled_by = record.get("enrolled_by_principal_id")
        if (not isinstance(approved_by, str)
            or not isinstance(enrolled_by, str)
            or not approved_by or not enrolled_by
            or approved_by in {enrolled_by, identity.identity_id}
            or enrolled_by == identity.identity_id
            or record.get("approval_state") != "APPROVED"
            or not isinstance(record.get("enrollment_evidence_sha3_512"), str)
            or not re.fullmatch(r"[0-9a-f]{128}", record["enrollment_evidence_sha3_512"])):
            raise CandidatePortalSessionError("HR18_CANDIDATE_ENROLLMENT_GOVERNANCE_INVALID")
        return {
            "tenant_id": tenant_id,
            "candidate_id": candidate_id,
            "authenticated_candidate_principal_id": identity.identity_id,
            "subject_binding_sha3_512": expected_subject_binding_sha3_512,
            "enrollment_evidence_sha3_512": record["enrollment_evidence_sha3_512"],
            "candidate_portal_authorized": "true",
            "offer_accepted": "false",
            "employee_admitted": "false",
        }


# ARTIFACT: tools/eos/saas/hr/offer_candidate_session_admission.py
# VERSION: v1.1.0-CANDIDATE-CAPACITY-SESSION-LOCK
# AUTHORITY BOUNDARY: Read-only independently approved candidate enrollment; EOS authenticates session; no role grants or business IAM fallback.
# TENANT POSTURE: Exact candidate principal, tenant, subject digest and approved evidence required.
# FAIL-CLOSED POSTURE: No active candidate enrollment, expired session, revoked record or self-approval admitted.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
