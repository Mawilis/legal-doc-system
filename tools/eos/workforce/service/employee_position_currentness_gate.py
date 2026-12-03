"""TITLE: WILSY OS Effective-Dated Employee Position Admission Gate
VERSION: v1.3.0-P0-LIVE-EXTERNAL-ISSUER-ACCREDITATION
AUTHORITY: Existing HR source-owned employee directory, approved organization
           structure and governed employee-position assignment; protected
           principal-to-employee identity binding must be independently verified.
EPITOME: Require exact tenant, principal, employee, approved position and
         department at observed time without granting employment or IAM.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/workforce/service/employee_position_currentness_gate.py
COLLABORATION / OWNERSHIP: HR03 governed assignments, HR directory, workforce
         relationship currentness and source-authorized module recipient admission.
CERTIFICATION / UPDATE DATE: 2026-12-04
CHANGELOG: v1.3.0-P0-LIVE-EXTERNAL-ISSUER-ACCREDITATION freezes employee work if independently verified issuer accreditation is withdrawn, expired or diverges from pinned public key.
HISTORICAL CHANGELOG: v1.2.0-P0-LIVE-SIGNED-IDENTITY-RECEIPT-REVALIDATION recomputes signed Ed25519 proof against current receipt, exact issuer key and independent maker/checker provenance for every employee admission read; revoked receipt freezes work.
HISTORICAL CHANGELOG: v1.1.0-P0-SIGNED-PROOF-AND-TRUST-LIVE-CURRENTNESS refuses expired signed identity evidence or revoked/expired issuer trust on every EMPLOYEE current-position admission read.
HISTORICAL CHANGELOG: v1.0.1-P0-BIDIRECTIONAL-IDENTITY-CURRENTNESS denies a VERIFIED employee ID mapped to multiple principals and invalid effective dates; still read-only and no trust issued.
HISTORICAL CHANGELOG: v1.0.0-P0-EFFECTIVE-EMPLOYEE-POSITION-READ-GATE verifies
           independent identity linkage and dated HR graph before delegated
           EMPLOYEE work; never creates a workforce relationship or identity map.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Opaque IDs only; no PII or full HR documents exposed.
TENANT BOUNDARY: Exact tenant on every source query; no alias or fallback.
AUTHORITY BOUNDARY: Read-only prerequisite, never authorizes IAM, signs an
                    agreement, admits employment or allocates budget.
TRANSACTION BOUNDARY: Caller-owned Mongo transaction across source reads.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from datetime import date, datetime, timezone
from typing import Any, Final

from pymongo.errors import PyMongoError
from tools.eos.workforce.service.employee_identity_signature_verifier import (
    verify_employee_identity_attestation, EmployeeIdentityProofDenied,
)
from tools.eos.workforce.service.identity_issuer_accreditation_currentness import (
    require_current_identity_issuer_accreditation, IdentityIssuerAccreditationDenied,
)

VERSION: Final[str] = "v1.3.0-P0-LIVE-EXTERNAL-ISSUER-ACCREDITATION"
BINDINGS_COLLECTION: Final[str] = "hr_employee_principal_bindings"
ASSIGNMENTS_COLLECTION: Final[str] = "hr_organization_assignments"
STRUCTURE_COLLECTION: Final[str] = "hr_organization_records"
EMPLOYEES_COLLECTION: Final[str] = "employees"
TRUST_COLLECTION: Final[str] = "hr_employee_identity_issuer_trust"
RECEIPTS_COLLECTION: Final[str] = "hr_employee_identity_verification_receipts"


class EmployeePositionCurrentnessDenied(RuntimeError):
    """No verified principal-employee-position source chain is available."""

    def __init__(self, code: str = "EMPLOYEE_POSITION_NOT_CURRENT") -> None:
        self.code = code
        super().__init__(code)


def require_effective_employee_position(
    *, tenant_id: str, principal_id: str, database: Any,
    session: Any, observed_at: datetime,
) -> dict[str, str | int]:
    """Verify source truth, with no fallback from job title, role or UI claim.

    The protected binding collection is a prerequisite, not an invitation to
    write unverified records. Until an independently governed issuer provides
    a VERIFIED binding, an EMPLOYEE cannot pass this gate. One principal and
    one employee must be uniquely linked at the observed date; ambiguous
    matches deny. This function does not create such a link.
    """
    if (
        not isinstance(tenant_id, str) or not tenant_id
        or tenant_id != tenant_id.strip()
        or not isinstance(principal_id, str) or not principal_id
        or principal_id != principal_id.strip()
        or database is None or session is None
        or not isinstance(observed_at, datetime)
        or observed_at.tzinfo is None or observed_at.utcoffset() is None
    ):
        raise EmployeePositionCurrentnessDenied("EMPLOYEE_POSITION_SOURCE_INVALID")
    at = observed_at.astimezone(timezone.utc).date().isoformat()
    try:
        binding_rows = list(database[BINDINGS_COLLECTION].find(
            {"tenant_id": tenant_id, "principal_id": principal_id,
             "status": "VERIFIED"},
            {"_id": 0, "employee_id": 1, "effective_from": 1,
             "effective_until": 1, "verification_reference": 1,
             "verified_by": 1, "created_by": 1, "revision": 1,
             "proof_expires_at": 1, "proof_issuer_id": 1,
             "trust_key_id": 1, "evidence_fingerprint": 1},
            session=session,
        ).limit(2))
        if len(binding_rows) != 1:
            raise EmployeePositionCurrentnessDenied()
        binding = binding_rows[0]
        employee_id = binding.get("employee_id")
        if (
            not isinstance(employee_id, str) or not employee_id
            or employee_id != employee_id.strip()
            or not isinstance(binding.get("verification_reference"), str)
            or not binding["verification_reference"].strip()
            or not isinstance(binding.get("verified_by"), str)
            or not binding["verified_by"].strip()
            or binding["verified_by"] == principal_id
            or type(binding.get("revision")) is not int
            or binding["revision"] < 1
            or not isinstance(binding.get("effective_from"), str)
            or binding["effective_from"] > at
            or (binding.get("effective_until") is not None
                and (not isinstance(binding["effective_until"], str)
                     or at >= binding["effective_until"]))
        ):
            raise EmployeePositionCurrentnessDenied()
        # A principal cannot be certified if the same employee ID has more
        # than one VERIFIED principal link. The identity issuer must enforce
        # uniqueness at write time; the read gate also denies historical
        # ambiguity until that protection is certified.
        reverse = list(database[BINDINGS_COLLECTION].find(
            {"tenant_id": tenant_id, "employee_id": employee_id,
             "status": "VERIFIED"},
            {"_id": 0, "principal_id": 1},
            session=session,
        ).limit(2))
        if len(reverse) != 1 or reverse[0].get("principal_id") != principal_id:
            raise EmployeePositionCurrentnessDenied()
        for value in (
            binding["effective_from"],
            binding.get("effective_until"),
        ):
            if value is not None:
                try:
                    if date.fromisoformat(value).isoformat() != value:
                        raise ValueError("non-canonical ISO date")
                except ValueError as error:
                    raise EmployeePositionCurrentnessDenied() from error
        proof_expires = binding.get("proof_expires_at")
        if (not isinstance(proof_expires, datetime)
                or not isinstance(binding.get("evidence_fingerprint"), str)
                or len(binding["evidence_fingerprint"]) != 128
                or not isinstance(binding.get("proof_issuer_id"), str)
                or not binding["proof_issuer_id"]
                or not isinstance(binding.get("trust_key_id"), str)
                or not binding["trust_key_id"]):
            raise EmployeePositionCurrentnessDenied()
        # PyMongo may decode trusted UTC BSON with tzinfo=None. This is
        # permitted only for *server-owned* custody timestamps, never claim
        # strings controlled by a candidate or browser.
        if proof_expires.tzinfo is None:
            proof_expires = proof_expires.replace(tzinfo=timezone.utc)
        if observed_at.astimezone(timezone.utc) >= proof_expires:
            raise EmployeePositionCurrentnessDenied()
        trust = database[TRUST_COLLECTION].find_one({
            "tenant_id": tenant_id,
            "issuer_id": binding["proof_issuer_id"],
            "trust_key_id": binding["trust_key_id"],
            "status": "APPROVED",
        }, {"_id": 0, "approved_by": 1, "effective_from": 1,
            "expires_at": 1, "tenant_id": 1, "status": 1,
            "issuer_id": 1, "trust_key_id": 1,
            "public_key_base64": 1,
            "public_key_sha3_512": 1,
            "accreditation_reference": 1, "external_verified_by": 1,
            "created_by": 1}, session=session)
        if not isinstance(trust, dict):
            raise EmployeePositionCurrentnessDenied()
        trust_from, trust_until = trust.get("effective_from"), trust.get("expires_at")
        if not isinstance(trust_from, datetime) or not isinstance(trust_until, datetime):
            raise EmployeePositionCurrentnessDenied()
        if trust_from.tzinfo is None:
            trust_from = trust_from.replace(tzinfo=timezone.utc)
        if trust_until.tzinfo is None:
            trust_until = trust_until.replace(tzinfo=timezone.utc)
        if (not trust_from <= observed_at.astimezone(timezone.utc) < trust_until
                or not isinstance(trust.get("approved_by"), str)
                or not trust["approved_by"]
                or trust["approved_by"] in (
                    principal_id, binding["proof_issuer_id"],
                )):
            raise EmployeePositionCurrentnessDenied()
        require_current_identity_issuer_accreditation(
            database=database, session=session, tenant_id=tenant_id,
            trust=trust, observed_at=observed_at,
            prohibited_principals=(
                binding["verified_by"], binding.get("created_by"),
                principal_id,
            ),
        )
        receipt_rows = list(database[RECEIPTS_COLLECTION].find({
            "tenant_id": tenant_id, "principal_id": principal_id,
            "employee_id": employee_id,
            "evidence_reference": binding["verification_reference"],
            "issuer_id": binding["proof_issuer_id"],
            "status": "VERIFIED",
        }, {"_id": 0, "claim": 1, "signature_base64": 1},
            session=session).limit(2))
        if len(receipt_rows) != 1 or not isinstance(
                receipt_rows[0].get("claim"), dict):
            raise EmployeePositionCurrentnessDenied()
        if (not isinstance(binding.get("created_by"), str)
                or not binding["created_by"]):
            raise EmployeePositionCurrentnessDenied()
        verified_fingerprint = verify_employee_identity_attestation(
            claim=receipt_rows[0]["claim"],
            signature_base64=receipt_rows[0].get("signature_base64"),
            trust=trust,
            tenant_id=tenant_id, employee_id=employee_id,
            principal_id=principal_id,
            evidence_reference=binding["verification_reference"],
            checker_principal_id=binding["verified_by"],
            maker_principal_id=binding["created_by"],
            now=observed_at,
        )
        if verified_fingerprint != binding["evidence_fingerprint"]:
            raise EmployeePositionCurrentnessDenied()
        employee = database[EMPLOYEES_COLLECTION].find_one(
            {"tenantId": tenant_id, "employeeId": employee_id,
             "isActive": True, "deletedAt": None},
            {"_id": 1}, session=session,
        )
        if employee is None:
            raise EmployeePositionCurrentnessDenied()
        assignment = database[ASSIGNMENTS_COLLECTION].find_one(
            {"tenant_id": tenant_id, "employee_id": employee_id, "status": "ACTIVE"},
            {"_id": 0, "position_id": 1, "department_id": 1,
             "effective_from": 1, "revision": 1, "decision_id": 1},
            session=session,
        )
        if not isinstance(assignment, dict):
            raise EmployeePositionCurrentnessDenied()
        pos = assignment.get("position_id")
        dep = assignment.get("department_id")
        if (
            not isinstance(pos, str) or not pos or not isinstance(dep, str) or not dep
            or type(assignment.get("revision")) is not int
            or assignment["revision"] < 1
            or not isinstance(assignment.get("decision_id"), str)
            or not assignment["decision_id"]
            or not isinstance(assignment.get("effective_from"), str)
            or assignment["effective_from"] > at
        ):
            raise EmployeePositionCurrentnessDenied()
        for kind, identifier in (("POSITION", pos), ("DEPARTMENT", dep)):
            structure = database[STRUCTURE_COLLECTION].find_one(
                {"tenant_id": tenant_id, "kind": kind,
                 "record_id": identifier, "status": "APPROVED"},
                {"_id": 0, "effective_from": 1, "department_id": 1},
                session=session,
            )
            if (
                not isinstance(structure, dict)
                or not isinstance(structure.get("effective_from"), str)
                or structure["effective_from"] > at
                or (kind == "POSITION"
                    and structure.get("department_id") != dep)
            ):
                raise EmployeePositionCurrentnessDenied()
        return {
            "employee_id": employee_id,
            "position_id": pos,
            "department_id": dep,
            "assignment_revision": assignment["revision"],
            "binding_revision": binding["revision"],
            "effective_at": at,
        }
    except EmployeePositionCurrentnessDenied:
        raise
    except IdentityIssuerAccreditationDenied as error:
        raise EmployeePositionCurrentnessDenied(
            "EMPLOYEE_ISSUER_ACCREDITATION_NOT_CURRENT"
        ) from error
    except EmployeeIdentityProofDenied as error:
        raise EmployeePositionCurrentnessDenied(
            "EMPLOYEE_IDENTITY_EVIDENCE_NOT_CURRENT"
        ) from error
    except (PyMongoError, KeyError, TypeError, ValueError, AttributeError) as error:
        raise EmployeePositionCurrentnessDenied(
            "EMPLOYEE_POSITION_SOURCE_UNAVAILABLE"
        ) from error


__all__ = [
    "VERSION", "EmployeePositionCurrentnessDenied",
    "require_effective_employee_position",
    "BINDINGS_COLLECTION", "ASSIGNMENTS_COLLECTION",
    "STRUCTURE_COLLECTION", "EMPLOYEES_COLLECTION", "TRUST_COLLECTION",
    "RECEIPTS_COLLECTION",
]
# ARTIFACT: tools/eos/workforce/service/employee_position_currentness_gate.py
# VERSION: v1.3.0-P0-LIVE-EXTERNAL-ISSUER-ACCREDITATION
# AUTHORITY BOUNDARY: Requires independent verified binding; creates none.
# TENANT POSTURE: Strict tenant on each source read.
# FAIL-CLOSED POSTURE: Future, absent, released, ambiguous or unverified deny.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
