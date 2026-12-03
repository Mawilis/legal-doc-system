"""TITLE: WILSY OS Universal Workforce Emission Acceptance Contract
VERSION: v1.3.0-P0-WORKFORCE-EVIDENCE-CURRENTNESS
AUTHORITY: EOS authoritative module emitters, source-owned task events, IAM.
EPITOME: Certify module workforce integration only with four independently
         sourced EOS records and seven real-tenant acceptance gates.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/workspaces/domain/workforce_module_emission_contract.py
COLLABORATION / OWNERSHIP: My Work aggregation; HR, Sales, CRM, Billing, POS,
         Legal, Finance, AI, Analytics, Security, HQ, Customer Success emitters.
CERTIFICATION / UPDATE DATE: 2026-12-04
CHANGELOG: v1.3.0-P0-WORKFORCE-EVIDENCE-CURRENTNESS denies source revision regression and any of seven independent gate verifications predating actual completion.
HISTORICAL CHANGELOG: v1.2.0-P0-DOMAIN-WORK-COMPLETION-TRANSITION-PROOF requires source events to explicitly attest WORK_EMITTED, OWNER_ASSIGNED and WORK_COMPLETED, with the canonical work state COMPLETED; labels alone no longer pass.
HISTORICAL CHANGELOG: v1.1.0-P0-FOUR-AXIS-MODULE-EVIDENCE-PINNING pins each independent EOS evidence record and acceptance gate to exact surface, role, authority and business model; CRM work cannot certify POS/Billing by relabeling.
HISTORICAL CHANGELOG: v1.0.0-P0-THIRTEEN-SURFACE-WORK-EMISSION-CONTRACT registers
           §2 surfaces, validates source-emission, owner edge, completion-event
           and seven-gate evidence without accepting UI/seed/mock records.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Opaque references only. Never returns task contents.
TENANT BOUNDARY: Exact authenticated tenant and owning principal required.
AUTHORITY BOUNDARY: Pure validation, never grants IAM, work or approval.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from enum import StrEnum
from typing import Any, Final, Mapping

VERSION: Final[str] = "v1.3.0-P0-WORKFORCE-EVIDENCE-CURRENTNESS"
SCHEMA: Final[str] = "WILSY-WORKFORCE-MODULE-EMISSION-ATTESTATION/V1"


class WorkforceSurface(StrEnum):
    HEADQUARTERS = "HEADQUARTERS"
    PEOPLE_HR = "PEOPLE_HR"
    MY_WORK = "MY_WORK"
    SALES = "SALES"
    CRM = "CRM"
    BILLING = "BILLING"
    POS = "POS"
    LEGAL_OPS = "LEGAL_OPS"
    FINANCE = "FINANCE"
    AI_INTELLIGENCE = "AI_INTELLIGENCE"
    ANALYTICS_REPORTS = "ANALYTICS_REPORTS"
    SECURITY_RISK = "SECURITY_RISK"
    CUSTOMER_SUCCESS = "CUSTOMER_SUCCESS"


SURFACES: Final[tuple[WorkforceSurface, ...]] = tuple(WorkforceSurface)
GATES: Final[tuple[str, ...]] = (
    "AUTHENTICATED_TENANT_WORKFORCE",
    "EFFECTIVE_CAPACITY_IAM",
    "CANONICAL_EOS_WORK",
    "OWNER_EXECUTE_EVIDENCE_SUBMIT",
    "INDEPENDENT_GOVERNED_DECISION",
    "PERSISTED_OUTCOME_AUDIT",
    "REVOCATION_FREEZE_HISTORY",
)
REQUIRED_LINKS: Final[tuple[str, ...]] = (
    "DOMAIN_EMISSION_EVENT",
    "CANONICAL_WORK_ITEM",
    "AUTHENTICATED_OWNER_EDGE",
    "AUTHORITATIVE_COMPLETION_EVENT",
)
EVENT_SEMANTICS: Final[dict[str, str]] = {
    "DOMAIN_EMISSION_EVENT": "WORK_EMITTED",
    "CANONICAL_WORK_ITEM": "COMPLETED",
    "AUTHENTICATED_OWNER_EDGE": "OWNER_ASSIGNED",
    "AUTHORITATIVE_COMPLETION_EVENT": "WORK_COMPLETED",
}
FORBIDDEN_ORIGINS: Final[frozenset[str]] = frozenset({
    "MOCK", "SEED", "ILLUSTRATION", "REACT_STATE", "CLIENT_ONLY", "SCREENSHOT",
    "DASHBOARD", "ADAPTER", "SERVICE_FILE",
})


class WorkforceEmissionError(ValueError):
    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


def _ref(record: Any, *, tenant_id: str, work_id: str,
         category: str, surface: WorkforceSurface,
         role: str, authority: str,
         business_model: str) -> tuple[str, datetime]:
    if not isinstance(record, Mapping):
        raise WorkforceEmissionError("WORKFORCE_SOURCE_EVIDENCE_MISSING")
    identity = record.get("record_id")
    at = record.get("occurred_at")
    if (
        record.get("tenant_id") != tenant_id
        or record.get("work_id") != work_id
        or record.get("evidence_type") != category
        or record.get("authoritative_transition") != EVENT_SEMANTICS[category]
        or record.get("surface") != surface.value
        or record.get("role") != role
        or record.get("authority") != authority
        or record.get("business_model") != business_model
        or not isinstance(identity, str) or not identity.strip()
        or identity != identity.strip()
        or record.get("source_verified") is not True
        or record.get("source_origin") in FORBIDDEN_ORIGINS
        or record.get("source_origin") != "EOS_DURABLE_SOURCE"
        or not isinstance(at, datetime) or at.tzinfo is None
        or at.utcoffset() is None
        or not isinstance(record.get("source_revision"), int)
        or isinstance(record["source_revision"], bool)
        or record["source_revision"] < 1
    ):
        raise WorkforceEmissionError("WORKFORCE_SOURCE_EVIDENCE_INVALID")
    return identity, at.astimezone(timezone.utc)


@dataclass(frozen=True, slots=True)
class WorkforceEmissionCertificate:
    tenant_id: str
    surface: WorkforceSurface
    role: str
    authority: str
    business_model: str
    work_type: str
    work_id: str
    owner_principal_id: str
    source_event_id: str
    completion_event_id: str
    acceptance_scope: str
    source_evidence_ids: tuple[str, ...]
    certified_at: datetime


def certify_workforce_emission(
    *, tenant_id: str, surface: WorkforceSurface,
    work_type: str, work_id: str, owner_principal_id: str,
    role: str, authority: str, business_model: str,
    acceptance_scope: str, evidence: Mapping[str, Mapping[str, Any]],
    gates: Mapping[str, Mapping[str, Any]],
) -> WorkforceEmissionCertificate:
    """Validate a source-supplied certificate without manufacturing evidence.

    Caller must independently retrieve EOS/Atlas source records in one
    tenant-authorized snapshot. This pure boundary rejects unverified claims;
    a caller-provided object is NOT alone sufficient for live certification.
    """
    for value in (tenant_id, work_type, work_id, owner_principal_id,
                  role, authority, business_model, acceptance_scope):
        if (not isinstance(value, str) or not value
                or value != value.strip()):
            raise WorkforceEmissionError("WORKFORCE_CERTIFICATE_SCOPE_INVALID")
    if not isinstance(surface, WorkforceSurface):
        raise WorkforceEmissionError("WORKFORCE_SURFACE_UNKNOWN")
    if acceptance_scope.upper() in {"ALL", "ANY", "GLOBAL", "PRODUCTION_READY"}:
        raise WorkforceEmissionError("WORKFORCE_CERTIFICATE_SCOPE_TOO_BROAD")
    if not isinstance(evidence, Mapping) or frozenset(evidence) != frozenset(REQUIRED_LINKS):
        raise WorkforceEmissionError("WORKFORCE_EMISSION_LINKS_INCOMPLETE")
    if not isinstance(gates, Mapping) or frozenset(gates) != frozenset(GATES):
        raise WorkforceEmissionError("WORKFORCE_SEVEN_GATES_INCOMPLETE")
    ids: list[str] = []
    chronology: list[datetime] = []
    revisions: list[int] = []
    for category in REQUIRED_LINKS:
        record = evidence[category]
        identity, at = _ref(
            record, tenant_id=tenant_id, work_id=work_id, category=category,
            surface=surface, role=role, authority=authority,
            business_model=business_model,
        )
        if record.get("work_type") != work_type:
            raise WorkforceEmissionError("WORKFORCE_WORK_TYPE_MISMATCH")
        if record.get("owner_principal_id") != owner_principal_id:
            raise WorkforceEmissionError("WORKFORCE_OWNER_EDGE_INVALID")
        ids.append(identity)
        chronology.append(at)
        revisions.append(record["source_revision"])
    if (
        len(set(ids)) != len(ids)
        or chronology != sorted(chronology)
        or revisions != sorted(revisions)
    ):
        raise WorkforceEmissionError("WORKFORCE_EVENT_LINEAGE_INVALID")
    # The completion event must not be independently verified by an
    # earlier gate readback. A source revision can advance but not regress.
    completed_at = chronology[-1]
    for gate in GATES:
        record = gates[gate]
        if not isinstance(record, Mapping):
            raise WorkforceEmissionError("WORKFORCE_GATE_UNVERIFIED")
        if (record.get("accepted") is not True
            or record.get("tenant_id") != tenant_id
            or record.get("work_id") != work_id
            or record.get("owner_principal_id") != owner_principal_id
            or record.get("surface") != surface.value
            or record.get("role") != role
            or record.get("authority") != authority
            or record.get("business_model") != business_model
            or record.get("acceptance_scope") != acceptance_scope
            or record.get("source") != "EOS_INDEPENDENT_READBACK"
            or not isinstance(record.get("audit_event_id"), str)
            or not record["audit_event_id"]
            or not isinstance(record.get("verified_at"), datetime)
            or record["verified_at"].tzinfo is None
            or record["verified_at"].utcoffset() is None
            or record["verified_at"].astimezone(timezone.utc) < completed_at):
            raise WorkforceEmissionError("WORKFORCE_GATE_UNVERIFIED")
    return WorkforceEmissionCertificate(
        tenant_id=tenant_id, surface=surface, role=role,
        authority=authority, business_model=business_model,
        work_type=work_type,
        work_id=work_id, owner_principal_id=owner_principal_id,
        source_event_id=ids[0], completion_event_id=ids[-1],
        acceptance_scope=acceptance_scope,
        source_evidence_ids=tuple(ids),
        certified_at=max(gates[gate]["verified_at"] for gate in GATES),
    )


def pending_surfaces(
    certificates: tuple[WorkforceEmissionCertificate, ...],
) -> tuple[WorkforceSurface, ...]:
    """Missing module certificates remain OPEN; a source file is not proof."""
    return tuple(surface for surface in SURFACES
                 if not any(isinstance(c, WorkforceEmissionCertificate)
                            and c.surface is surface for c in certificates))


__all__ = [
    "VERSION", "SCHEMA", "WorkforceSurface", "SURFACES", "GATES",
    "REQUIRED_LINKS", "EVENT_SEMANTICS", "FORBIDDEN_ORIGINS",
    "WorkforceEmissionError",
    "WorkforceEmissionCertificate", "certify_workforce_emission",
    "pending_surfaces",
]
# ARTIFACT: tools/eos/workspaces/domain/workforce_module_emission_contract.py
# VERSION: v1.3.0-P0-WORKFORCE-EVIDENCE-CURRENTNESS
# AUTHORITY BOUNDARY: Validating source evidence does not create authority.
# TENANT POSTURE: Exact worker/tenant/work identity.
# FAIL-CLOSED POSTURE: No event/owner/completion or gate => NOT CERTIFIED.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
