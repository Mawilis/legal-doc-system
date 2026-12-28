"""WILSY OS candidate and employment-offer lifecycle domain.
TITLE: WILSY HR Candidate and Employment Offer Lifecycle Domain
VERSION: v1.1.5-LEGACY-FINGERPRINT-EXCLUSION
AUTHORITY: Wilsy OS Core Governance
EPITOME: Privacy-conscious candidate and offer lifecycle state with revision-bound decisions, independent checker controls, and narrowly scoped canonical Founder first-hire compensating review.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/domain/hiring_lifecycle.py
COLLABORATION / OWNERSHIP: WILSY OS Engineering; authoritative domain invariants consumed by Python EOS.
CERTIFICATION / UPDATE DATE: 2026-12-28
CHANGELOG: v1.1.5-LEGACY-FINGERPRINT-EXCLUSION validates and narrows every persisted candidate/offer field before construction, explicitly narrows legacy decision mappings before fingerprint verification, narrows normalized lifecycle state to enum types, and retains revision-bound Owner compensating-review invariants.
COMPLIANCE: POPIA and applicable employment, privacy, and records-governance requirements.
SECURITY / PRIVACY POSTURE: Candidate PII remains in governed HR sources; opaque references, strict schema hydration, and fingerprint tamper detection are retained.
TENANT BOUNDARY: Exact tenant isolation; Owner compensating review is limited to the canonical WILSY employer tenant.
AUTHORITY BOUNDARY: Domain invariants do not grant identity or authority; authenticated Python EOS tenant policy remains authoritative.
FINANCIAL AUTHORITY BOUNDARY: No payroll, payment, settlement, commitment release, or other financial execution authority is created.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timezone
from enum import StrEnum
import hashlib
import hmac
import json
import re
from typing import Final

from tools.eos.auth.workspace_bootstrap_projection import WILSY_COMPANY_TENANT_ID

VERSION: Final[str] = "v1.1.5-LEGACY-FINGERPRINT-EXCLUSION"
SCHEMA: Final[str] = "wilsy.hr.hiring_lifecycle.v1"
_HEX_512 = re.compile(r"^[0-9a-f]{128}$")
_CURRENCY = re.compile(r"^[A-Z]{3}$")


class HiringLifecycleError(ValueError):
    """Invalid candidate or offer lifecycle state."""


def _required(name: str, value: object, maximum: int = 240) -> str:
    if not isinstance(value, str) or not value or value != value.strip() or len(value) > maximum:
        raise HiringLifecycleError(f"HIRING_{name.upper()}_INVALID")
    return value


def _aware(value: datetime) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise HiringLifecycleError("HIRING_TIMESTAMP_MUST_BE_TIMEZONE_AWARE")
    return value.astimezone(timezone.utc)



def _persisted_mapping(value: object, expected: set[str], error_code: str) -> dict[str, object]:
    """Validate a persisted object shape before any field is interpreted."""
    if not isinstance(value, dict) or set(value) != expected:
        raise HiringLifecycleError(error_code)
    return value


def _persisted_string(value: object, error_code: str) -> str:
    if not isinstance(value, str):
        raise HiringLifecycleError(error_code)
    return value


def _persisted_datetime(value: object, error_code: str) -> datetime:
    if not isinstance(value, str):
        raise HiringLifecycleError(error_code)
    try:
        return datetime.fromisoformat(value)
    except ValueError as error:
        raise HiringLifecycleError(error_code) from error


def _persisted_date(value: object, error_code: str) -> date:
    if not isinstance(value, str):
        raise HiringLifecycleError(error_code)
    try:
        parsed = date.fromisoformat(value)
    except ValueError as error:
        raise HiringLifecycleError(error_code) from error
    if isinstance(parsed, datetime):
        raise HiringLifecycleError(error_code)
    return parsed


def _persisted_integer(value: object, error_code: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise HiringLifecycleError(error_code)
    return value


def _fingerprint(payload: dict[str, object]) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha3_512(raw).hexdigest()


class CandidateStage(StrEnum):
    APPLIED = "APPLIED"
    SCREENING = "SCREENING"
    INTERVIEW = "INTERVIEW"
    REFERENCE_CHECK = "REFERENCE_CHECK"
    SELECTED = "SELECTED"
    DECLINED = "DECLINED"
    WITHDRAWN = "WITHDRAWN"


_CANDIDATE_NEXT = {
    CandidateStage.APPLIED: {CandidateStage.SCREENING},
    CandidateStage.SCREENING: {CandidateStage.INTERVIEW},
    CandidateStage.INTERVIEW: {CandidateStage.REFERENCE_CHECK},
    CandidateStage.REFERENCE_CHECK: {CandidateStage.SELECTED},
    CandidateStage.SELECTED: set(),
    CandidateStage.DECLINED: set(),
    CandidateStage.WITHDRAWN: set(),
}


@dataclass(frozen=True, slots=True)
class CandidateStageEvidence:
    actor_principal_id: str
    target_stage: CandidateStage
    reason: str
    evidence_reference: str
    evidence_fingerprint: str
    occurred_at: datetime

    def __post_init__(self) -> None:
        object.__setattr__(self, "actor_principal_id", _required("candidate_actor", self.actor_principal_id))
        object.__setattr__(self, "reason", _required("candidate_stage_reason", self.reason, 2000))
        object.__setattr__(self, "evidence_reference", _required("candidate_evidence_reference", self.evidence_reference))
        if not isinstance(self.evidence_fingerprint, str) or not _HEX_512.fullmatch(self.evidence_fingerprint):
            raise HiringLifecycleError("HIRING_CANDIDATE_EVIDENCE_FINGERPRINT_INVALID")
        try:
            object.__setattr__(self, "target_stage", CandidateStage(self.target_stage))
        except (TypeError, ValueError) as error:
            raise HiringLifecycleError("HIRING_CANDIDATE_STAGE_INVALID") from error
        object.__setattr__(self, "occurred_at", _aware(self.occurred_at))

    def to_dict(self) -> dict[str, object]:
        return {
            "actor_principal_id": self.actor_principal_id,
            "target_stage": self.target_stage.value,
            "reason": self.reason,
            "evidence_reference": self.evidence_reference,
            "evidence_fingerprint": self.evidence_fingerprint,
            "occurred_at": self.occurred_at.isoformat(),
        }


@dataclass(frozen=True, slots=True)
class CandidateApplication:
    tenant_id: str
    candidate_id: str
    requisition_id: str
    candidate_profile_reference: str
    source: str
    created_by_principal_id: str
    created_at: datetime
    stage: CandidateStage = CandidateStage.APPLIED
    history: tuple[CandidateStageEvidence, ...] = ()
    revision: int = 1
    schema: str = SCHEMA
    version: str = VERSION
    fingerprint: str = ""

    def __post_init__(self) -> None:
        for name in ("tenant_id", "candidate_id", "requisition_id", "candidate_profile_reference", "source", "created_by_principal_id"):
            object.__setattr__(self, name, _required(name, getattr(self, name)))
        object.__setattr__(self, "created_at", _aware(self.created_at))
        try:
            stage = CandidateStage(self.stage)
        except (TypeError, ValueError) as error:
            raise HiringLifecycleError("HIRING_CANDIDATE_STAGE_INVALID") from error
        object.__setattr__(self, "stage", stage)
        if self.schema != SCHEMA or self.version != VERSION:
            raise HiringLifecycleError("HIRING_SCHEMA_VERSION_INVALID")
        if isinstance(self.revision, bool) or not isinstance(self.revision, int) or self.revision < 1:
            raise HiringLifecycleError("HIRING_CANDIDATE_REVISION_INVALID")
        if not isinstance(self.history, tuple) or len(self.history) != self.revision - 1:
            raise HiringLifecycleError("HIRING_CANDIDATE_HISTORY_REVISION_MISMATCH")
        if len(self.history) > 8 or any(not isinstance(x, CandidateStageEvidence) for x in self.history):
            raise HiringLifecycleError("HIRING_CANDIDATE_HISTORY_INVALID")
        expected = self.history[-1].target_stage if self.history else CandidateStage.APPLIED
        if stage is not expected:
            raise HiringLifecycleError("HIRING_CANDIDATE_STAGE_HISTORY_MISMATCH")
        digest = self._digest()
        if self.fingerprint and (not _HEX_512.fullmatch(self.fingerprint) or not hmac.compare_digest(self.fingerprint, digest)):
            raise HiringLifecycleError("HIRING_CANDIDATE_FINGERPRINT_MISMATCH")
        object.__setattr__(self, "fingerprint", digest)

    def _payload(self) -> dict[str, object]:
        return {
            "tenant_id": self.tenant_id, "candidate_id": self.candidate_id,
            "requisition_id": self.requisition_id,
            "candidate_profile_reference": self.candidate_profile_reference,
            "source": self.source, "created_by_principal_id": self.created_by_principal_id,
            "created_at": self.created_at.isoformat(), "stage": self.stage.value,
            "history": [item.to_dict() for item in self.history],
            "revision": self.revision, "schema": self.schema, "version": self.version,
        }

    def _digest(self) -> str:
        return _fingerprint(self._payload())

    def to_dict(self) -> dict[str, object]:
        return {**self._payload(), "fingerprint": self.fingerprint}

    @classmethod
    def from_dict(cls, payload: dict[str, object]) -> "CandidateApplication":
        expected = {
            "tenant_id", "candidate_id", "requisition_id", "candidate_profile_reference",
            "source", "created_by_principal_id", "created_at", "stage", "history",
            "revision", "schema", "version", "fingerprint",
        }
        values = _persisted_mapping(
            payload, expected, "HIRING_CANDIDATE_PERSISTED_SCHEMA_INVALID",
        )
        raw_history = values["history"]
        if not isinstance(raw_history, list):
            raise HiringLifecycleError("HIRING_CANDIDATE_HISTORY_INVALID")
        history: list[CandidateStageEvidence] = []
        evidence_keys = {
            "actor_principal_id", "target_stage", "reason", "evidence_reference",
            "evidence_fingerprint", "occurred_at",
        }
        for raw in raw_history:
            item = _persisted_mapping(
                raw, evidence_keys, "HIRING_CANDIDATE_EVIDENCE_SCHEMA_INVALID",
            )
            try:
                history.append(CandidateStageEvidence(
                    actor_principal_id=_persisted_string(item["actor_principal_id"], "HIRING_CANDIDATE_EVIDENCE_SCHEMA_INVALID"),
                    target_stage=CandidateStage(_persisted_string(item["target_stage"], "HIRING_CANDIDATE_EVIDENCE_SCHEMA_INVALID")),
                    reason=_persisted_string(item["reason"], "HIRING_CANDIDATE_EVIDENCE_SCHEMA_INVALID"),
                    evidence_reference=_persisted_string(item["evidence_reference"], "HIRING_CANDIDATE_EVIDENCE_SCHEMA_INVALID"),
                    evidence_fingerprint=_persisted_string(item["evidence_fingerprint"], "HIRING_CANDIDATE_EVIDENCE_SCHEMA_INVALID"),
                    occurred_at=_persisted_datetime(item["occurred_at"], "HIRING_CANDIDATE_EVIDENCE_SCHEMA_INVALID"),
                ))
            except (TypeError, ValueError) as error:
                if isinstance(error, HiringLifecycleError):
                    raise
                raise HiringLifecycleError("HIRING_CANDIDATE_EVIDENCE_SCHEMA_INVALID") from error
        try:
            return cls(
                tenant_id=_persisted_string(values["tenant_id"], "HIRING_CANDIDATE_PERSISTED_SCHEMA_INVALID"),
                candidate_id=_persisted_string(values["candidate_id"], "HIRING_CANDIDATE_PERSISTED_SCHEMA_INVALID"),
                requisition_id=_persisted_string(values["requisition_id"], "HIRING_CANDIDATE_PERSISTED_SCHEMA_INVALID"),
                candidate_profile_reference=_persisted_string(values["candidate_profile_reference"], "HIRING_CANDIDATE_PERSISTED_SCHEMA_INVALID"),
                source=_persisted_string(values["source"], "HIRING_CANDIDATE_PERSISTED_SCHEMA_INVALID"),
                created_by_principal_id=_persisted_string(values["created_by_principal_id"], "HIRING_CANDIDATE_PERSISTED_SCHEMA_INVALID"),
                created_at=_persisted_datetime(values["created_at"], "HIRING_CANDIDATE_PERSISTED_SCHEMA_INVALID"),
                stage=CandidateStage(_persisted_string(values["stage"], "HIRING_CANDIDATE_PERSISTED_SCHEMA_INVALID")),
                history=tuple(history),
                revision=_persisted_integer(values["revision"], "HIRING_CANDIDATE_PERSISTED_SCHEMA_INVALID"),
                schema=_persisted_string(values["schema"], "HIRING_CANDIDATE_PERSISTED_SCHEMA_INVALID"),
                version=_persisted_string(values["version"], "HIRING_CANDIDATE_PERSISTED_SCHEMA_INVALID"),
                fingerprint=_persisted_string(values["fingerprint"], "HIRING_CANDIDATE_PERSISTED_SCHEMA_INVALID"),
            )
        except (TypeError, ValueError) as error:
            if isinstance(error, HiringLifecycleError):
                raise
            raise HiringLifecycleError("HIRING_CANDIDATE_PERSISTED_SCHEMA_INVALID") from error

    def advance(
        self, target_stage: CandidateStage | str, evidence: CandidateStageEvidence,
        *, expected_revision: int,
    ) -> "CandidateApplication":
        if expected_revision != self.revision:
            raise HiringLifecycleError("HIRING_CANDIDATE_REVISION_CONFLICT")
        target = CandidateStage(target_stage)
        if target not in _CANDIDATE_NEXT[CandidateStage(self.stage)] and target not in {CandidateStage.DECLINED, CandidateStage.WITHDRAWN}:
            raise HiringLifecycleError("HIRING_CANDIDATE_TRANSITION_NOT_ALLOWED")
        if evidence.target_stage is not target:
            raise HiringLifecycleError("HIRING_CANDIDATE_EVIDENCE_STAGE_MISMATCH")
        return CandidateApplication(
            tenant_id=self.tenant_id, candidate_id=self.candidate_id,
            requisition_id=self.requisition_id,
            candidate_profile_reference=self.candidate_profile_reference,
            source=self.source, created_by_principal_id=self.created_by_principal_id,
            created_at=self.created_at, stage=target,
            history=(*self.history, evidence), revision=self.revision + 1,
        )


class OfferStatus(StrEnum):
    DRAFT = "DRAFT"
    SUBMITTED = "SUBMITTED"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    SENT = "SENT"
    ACCEPTED = "ACCEPTED"
    DECLINED = "DECLINED"
    WITHDRAWN = "WITHDRAWN"
    EXPIRED = "EXPIRED"


@dataclass(frozen=True, slots=True)
class OfferTerms:
    position_title: str
    employment_type: str
    work_location: str
    currency: str
    gross_compensation_minor: int
    pay_frequency: str
    start_date: date
    expires_at: datetime

    def __post_init__(self) -> None:
        for name in ("position_title", "employment_type", "work_location", "pay_frequency"):
            object.__setattr__(self, name, _required(f"offer_{name}", getattr(self, name)))
        if not isinstance(self.currency, str) or not _CURRENCY.fullmatch(self.currency):
            raise HiringLifecycleError("HIRING_OFFER_CURRENCY_INVALID")
        if self.pay_frequency not in {"MONTHLY", "ANNUAL", "WEEKLY", "FORTNIGHTLY", "HOURLY"}:
            raise HiringLifecycleError("HIRING_OFFER_PAY_FREQUENCY_INVALID")
        if isinstance(self.gross_compensation_minor, bool) or not isinstance(self.gross_compensation_minor, int) or self.gross_compensation_minor <= 0:
            raise HiringLifecycleError("HIRING_OFFER_COMPENSATION_INVALID")
        if not isinstance(self.start_date, date) or isinstance(self.start_date, datetime):
            raise HiringLifecycleError("HIRING_OFFER_START_DATE_INVALID")
        object.__setattr__(self, "expires_at", _aware(self.expires_at))

    def to_dict(self) -> dict[str, object]:
        return {
            "position_title": self.position_title, "employment_type": self.employment_type,
            "work_location": self.work_location, "currency": self.currency,
            "gross_compensation_minor": self.gross_compensation_minor,
            "pay_frequency": self.pay_frequency, "start_date": self.start_date.isoformat(),
            "expires_at": self.expires_at.isoformat(),
        }


@dataclass(frozen=True, slots=True)
class OfferDecision:
    decision_id: str
    actor_principal_id: str
    approved: bool
    reason: str
    decided_at: datetime
    reviewed_revision: int | None = None
    approval_mode: str = "INDEPENDENT_CHECKER"

    def __post_init__(self) -> None:
        object.__setattr__(self, "decision_id", _required("offer_decision_id", self.decision_id))
        object.__setattr__(self, "actor_principal_id", _required("offer_approver", self.actor_principal_id))
        object.__setattr__(self, "reason", _required("offer_decision_reason", self.reason, 2000))
        if type(self.approved) is not bool:
            raise HiringLifecycleError("HIRING_OFFER_DECISION_INVALID")
        if self.reviewed_revision is not None and (type(self.reviewed_revision) is not int or self.reviewed_revision < 1):
            raise HiringLifecycleError("HIRING_OFFER_DECISION_REVISION_INVALID")
        if self.approval_mode not in {"INDEPENDENT_CHECKER", "OWNER_COMPENSATING_REVIEW"}:
            raise HiringLifecycleError("HIRING_OFFER_DECISION_MODE_INVALID")
        object.__setattr__(self, "decided_at", _aware(self.decided_at))

    def to_dict(self) -> dict[str, object]:
        return {
            "decision_id": self.decision_id, "actor_principal_id": self.actor_principal_id,
            "approved": self.approved, "reason": self.reason,
            "decided_at": self.decided_at.isoformat(),
            "reviewed_revision": self.reviewed_revision,
            "approval_mode": self.approval_mode,
        }


@dataclass(frozen=True, slots=True)
class OfferAcceptanceEvidence:
    evidence_reference: str
    evidence_fingerprint: str
    accepted_at: datetime

    def __post_init__(self) -> None:
        object.__setattr__(self, "evidence_reference", _required("offer_acceptance_reference", self.evidence_reference))
        if not isinstance(self.evidence_fingerprint, str) or not _HEX_512.fullmatch(self.evidence_fingerprint):
            raise HiringLifecycleError("HIRING_OFFER_ACCEPTANCE_FINGERPRINT_INVALID")
        object.__setattr__(self, "accepted_at", _aware(self.accepted_at))

    def to_dict(self) -> dict[str, object]:
        return {
            "evidence_reference": self.evidence_reference,
            "evidence_fingerprint": self.evidence_fingerprint,
            "accepted_at": self.accepted_at.isoformat(),
        }


@dataclass(frozen=True, slots=True)
class OfferDeclineEvidence:
    evidence_reference: str
    evidence_fingerprint: str
    declined_at: datetime

    def __post_init__(self) -> None:
        object.__setattr__(self, "evidence_reference", _required("offer_decline_reference", self.evidence_reference))
        if not isinstance(self.evidence_fingerprint, str) or not _HEX_512.fullmatch(self.evidence_fingerprint):
            raise HiringLifecycleError("HIRING_OFFER_DECLINE_FINGERPRINT_INVALID")
        object.__setattr__(self, "declined_at", _aware(self.declined_at))

    def to_dict(self) -> dict[str, object]:
        return {
            "evidence_reference": self.evidence_reference,
            "evidence_fingerprint": self.evidence_fingerprint,
            "declined_at": self.declined_at.isoformat(),
        }


@dataclass(frozen=True, slots=True)
class EmploymentOffer:
    tenant_id: str
    offer_id: str
    requisition_id: str
    candidate_id: str
    terms: OfferTerms
    prepared_by_principal_id: str
    created_at: datetime
    status: OfferStatus = OfferStatus.DRAFT
    submitted_at: datetime | None = None
    decision: OfferDecision | None = None
    sent_at: datetime | None = None
    acceptance: OfferAcceptanceEvidence | None = None
    decline_evidence: OfferDeclineEvidence | None = None
    revision: int = 1
    schema: str = SCHEMA
    version: str = VERSION
    fingerprint: str = ""

    def __post_init__(self) -> None:
        for name in ("tenant_id", "offer_id", "requisition_id", "candidate_id", "prepared_by_principal_id"):
            object.__setattr__(self, name, _required(name, getattr(self, name)))
        if not isinstance(self.terms, OfferTerms):
            raise HiringLifecycleError("HIRING_OFFER_TERMS_REQUIRED")
        object.__setattr__(self, "created_at", _aware(self.created_at))
        if self.terms.expires_at <= self.created_at:
            raise HiringLifecycleError("HIRING_OFFER_EXPIRY_MUST_FOLLOW_CREATION")
        try:
            status = OfferStatus(self.status)
        except (TypeError, ValueError) as error:
            raise HiringLifecycleError("HIRING_OFFER_STATUS_INVALID") from error
        object.__setattr__(self, "status", status)
        if self.schema != SCHEMA or self.version != VERSION:
            raise HiringLifecycleError("HIRING_SCHEMA_VERSION_INVALID")
        if isinstance(self.revision, bool) or not isinstance(self.revision, int) or self.revision < 1:
            raise HiringLifecycleError("HIRING_OFFER_REVISION_INVALID")
        if self.submitted_at is not None:
            object.__setattr__(self, "submitted_at", _aware(self.submitted_at))
        if self.sent_at is not None:
            object.__setattr__(self, "sent_at", _aware(self.sent_at))
        if status is OfferStatus.DRAFT and any((self.submitted_at, self.decision, self.sent_at, self.acceptance, self.decline_evidence)):
            raise HiringLifecycleError("HIRING_OFFER_DRAFT_EVIDENCE_INVALID")
        if status in {OfferStatus.SUBMITTED, OfferStatus.APPROVED, OfferStatus.REJECTED, OfferStatus.SENT, OfferStatus.ACCEPTED, OfferStatus.DECLINED, OfferStatus.EXPIRED, OfferStatus.WITHDRAWN} and self.submitted_at is None:
            raise HiringLifecycleError("HIRING_OFFER_SUBMISSION_EVIDENCE_REQUIRED")
        if status in {OfferStatus.APPROVED, OfferStatus.REJECTED, OfferStatus.SENT, OfferStatus.ACCEPTED, OfferStatus.DECLINED, OfferStatus.EXPIRED, OfferStatus.WITHDRAWN} and self.decision is None:
            raise HiringLifecycleError("HIRING_OFFER_DECISION_EVIDENCE_REQUIRED")
        if self.decision is not None:
            expected = status is not OfferStatus.REJECTED
            if self.decision.approved is not expected:
                raise HiringLifecycleError("HIRING_OFFER_DECISION_STATUS_MISMATCH")
            if self.decision.actor_principal_id == self.prepared_by_principal_id:
                if not (
                    self.decision.approval_mode == "OWNER_COMPENSATING_REVIEW"
                    and self.tenant_id == WILSY_COMPANY_TENANT_ID
                ):
                    raise HiringLifecycleError("HIRING_OFFER_MAKER_CHECKER_VIOLATION")
            elif self.decision.approval_mode != "INDEPENDENT_CHECKER":
                raise HiringLifecycleError("HIRING_OFFER_DECISION_MODE_INVALID")
        if status in {OfferStatus.SENT, OfferStatus.ACCEPTED, OfferStatus.DECLINED, OfferStatus.EXPIRED} and self.sent_at is None:
            raise HiringLifecycleError("HIRING_OFFER_SENT_EVIDENCE_REQUIRED")
        if status is OfferStatus.ACCEPTED and self.acceptance is None:
            raise HiringLifecycleError("HIRING_OFFER_ACCEPTANCE_EVIDENCE_REQUIRED")
        if status is not OfferStatus.ACCEPTED and self.acceptance is not None:
            raise HiringLifecycleError("HIRING_OFFER_ACCEPTANCE_STATUS_MISMATCH")
        if status is OfferStatus.DECLINED and self.decline_evidence is None:
            raise HiringLifecycleError("HIRING_OFFER_DECLINE_EVIDENCE_REQUIRED")
        if status is not OfferStatus.DECLINED and self.decline_evidence is not None:
            raise HiringLifecycleError("HIRING_OFFER_DECLINE_STATUS_MISMATCH")
        digest = self._digest()
        if self.fingerprint and (not _HEX_512.fullmatch(self.fingerprint) or not hmac.compare_digest(self.fingerprint, digest)):
            raise HiringLifecycleError("HIRING_OFFER_FINGERPRINT_MISMATCH")
        object.__setattr__(self, "fingerprint", digest)

    def _payload(self) -> dict[str, object]:
        return {
            "tenant_id": self.tenant_id, "offer_id": self.offer_id,
            "requisition_id": self.requisition_id, "candidate_id": self.candidate_id,
            "terms": self.terms.to_dict(), "prepared_by_principal_id": self.prepared_by_principal_id,
            "created_at": self.created_at.isoformat(), "status": self.status.value,
            "submitted_at": self.submitted_at.isoformat() if self.submitted_at else None,
            "decision": self.decision.to_dict() if self.decision else None,
            "sent_at": self.sent_at.isoformat() if self.sent_at else None,
            "acceptance": self.acceptance.to_dict() if self.acceptance else None,
            "decline_evidence": self.decline_evidence.to_dict() if self.decline_evidence else None,
            "revision": self.revision, "schema": self.schema, "version": self.version,
        }

    def _digest(self) -> str:
        return _fingerprint(self._payload())

    def to_dict(self) -> dict[str, object]:
        return {**self._payload(), "fingerprint": self.fingerprint}

    @classmethod
    def from_dict(cls, payload: dict[str, object]) -> "EmploymentOffer":
        expected = {
            "tenant_id", "offer_id", "requisition_id", "candidate_id", "terms",
            "prepared_by_principal_id", "created_at", "status", "submitted_at",
            "decision", "sent_at", "acceptance", "decline_evidence", "revision",
            "schema", "version", "fingerprint",
        }
        values = _persisted_mapping(
            payload, expected, "HIRING_OFFER_PERSISTED_SCHEMA_INVALID",
        )
        terms_keys = {
            "position_title", "employment_type", "work_location", "currency",
            "gross_compensation_minor", "pay_frequency", "start_date", "expires_at",
        }
        raw_terms = _persisted_mapping(values["terms"], terms_keys, "HIRING_OFFER_TERMS_SCHEMA_INVALID")
        try:
            terms = OfferTerms(
                position_title=_persisted_string(raw_terms["position_title"], "HIRING_OFFER_TERMS_SCHEMA_INVALID"),
                employment_type=_persisted_string(raw_terms["employment_type"], "HIRING_OFFER_TERMS_SCHEMA_INVALID"),
                work_location=_persisted_string(raw_terms["work_location"], "HIRING_OFFER_TERMS_SCHEMA_INVALID"),
                currency=_persisted_string(raw_terms["currency"], "HIRING_OFFER_TERMS_SCHEMA_INVALID"),
                gross_compensation_minor=_persisted_integer(raw_terms["gross_compensation_minor"], "HIRING_OFFER_TERMS_SCHEMA_INVALID"),
                pay_frequency=_persisted_string(raw_terms["pay_frequency"], "HIRING_OFFER_TERMS_SCHEMA_INVALID"),
                start_date=_persisted_date(raw_terms["start_date"], "HIRING_OFFER_TERMS_SCHEMA_INVALID"),
                expires_at=_persisted_datetime(raw_terms["expires_at"], "HIRING_OFFER_TERMS_SCHEMA_INVALID"),
            )
        except (TypeError, ValueError) as error:
            if isinstance(error, HiringLifecycleError):
                raise
            raise HiringLifecycleError("HIRING_OFFER_TERMS_SCHEMA_INVALID") from error

        decision: OfferDecision | None = None
        raw_decision = values["decision"]
        legacy_decision_shape = isinstance(raw_decision, dict) and set(raw_decision) == {
            "decision_id", "actor_principal_id", "approved", "reason", "decided_at",
        }
        if raw_decision is not None:
            legacy_keys = {"decision_id", "actor_principal_id", "approved", "reason", "decided_at"}
            current_keys = legacy_keys | {"reviewed_revision", "approval_mode"}
            item = _persisted_mapping(
                raw_decision, legacy_keys if isinstance(raw_decision, dict) and set(raw_decision) == legacy_keys else current_keys,
                "HIRING_OFFER_DECISION_SCHEMA_INVALID",
            )
            if set(item) not in (legacy_keys, current_keys):
                raise HiringLifecycleError("HIRING_OFFER_DECISION_SCHEMA_INVALID")
            approved = item["approved"]
            if type(approved) is not bool:
                raise HiringLifecycleError("HIRING_OFFER_DECISION_SCHEMA_INVALID")
            reviewed_revision: int | None = None
            if "reviewed_revision" in item:
                raw_revision = item["reviewed_revision"]
                reviewed_revision = None if raw_revision is None else _persisted_integer(raw_revision, "HIRING_OFFER_DECISION_SCHEMA_INVALID")
            approval_mode = item.get("approval_mode", "INDEPENDENT_CHECKER")
            if not isinstance(approval_mode, str):
                raise HiringLifecycleError("HIRING_OFFER_DECISION_SCHEMA_INVALID")
            try:
                decision = OfferDecision(
                    decision_id=_persisted_string(item["decision_id"], "HIRING_OFFER_DECISION_SCHEMA_INVALID"),
                    actor_principal_id=_persisted_string(item["actor_principal_id"], "HIRING_OFFER_DECISION_SCHEMA_INVALID"),
                    approved=approved,
                    reason=_persisted_string(item["reason"], "HIRING_OFFER_DECISION_SCHEMA_INVALID"),
                    decided_at=_persisted_datetime(item["decided_at"], "HIRING_OFFER_DECISION_SCHEMA_INVALID"),
                    reviewed_revision=reviewed_revision,
                    approval_mode=approval_mode,
                )
            except (TypeError, ValueError) as error:
                if isinstance(error, HiringLifecycleError):
                    raise
                raise HiringLifecycleError("HIRING_OFFER_DECISION_SCHEMA_INVALID") from error

        def parse_optional_evidence(
            raw: object, keys: set[str], timestamp_key: str, error_code: str,
        ) -> tuple[str, str, datetime] | None:
            if raw is None:
                return None
            item = _persisted_mapping(raw, keys, error_code)
            return (
                _persisted_string(item["evidence_reference"], error_code),
                _persisted_string(item["evidence_fingerprint"], error_code),
                _persisted_datetime(item[timestamp_key], error_code),
            )

        stored_fingerprint = _persisted_string(
            values["fingerprint"], "HIRING_OFFER_PERSISTED_SCHEMA_INVALID",
        )
        if legacy_decision_shape:
            if not isinstance(raw_decision, dict):
                raise HiringLifecycleError("HIRING_OFFER_DECISION_SCHEMA_INVALID")
            legacy_payload = dict(values)
            legacy_payload["terms"] = terms.to_dict()
            legacy_payload["decision"] = dict(raw_decision)
            legacy_payload["created_at"] = _persisted_string(
                values["created_at"], "HIRING_OFFER_PERSISTED_SCHEMA_INVALID",
            )
            # The fingerprint authenticates the payload, never itself. Older
            # records use the legacy decision shape but the same exclusion rule.
            legacy_payload.pop("fingerprint", None)
            if not _HEX_512.fullmatch(stored_fingerprint) or not hmac.compare_digest(
                stored_fingerprint, _fingerprint(legacy_payload),
            ):
                raise HiringLifecycleError("HIRING_OFFER_FINGERPRINT_MISMATCH")

        acceptance_values = parse_optional_evidence(
            values["acceptance"],
            {"evidence_reference", "evidence_fingerprint", "accepted_at"},
            "accepted_at", "HIRING_OFFER_ACCEPTANCE_SCHEMA_INVALID",
        )
        acceptance = None if acceptance_values is None else OfferAcceptanceEvidence(
            evidence_reference=acceptance_values[0],
            evidence_fingerprint=acceptance_values[1],
            accepted_at=acceptance_values[2],
        )
        decline_values = parse_optional_evidence(
            values["decline_evidence"],
            {"evidence_reference", "evidence_fingerprint", "declined_at"},
            "declined_at", "HIRING_OFFER_DECLINE_SCHEMA_INVALID",
        )
        decline = None if decline_values is None else OfferDeclineEvidence(
            evidence_reference=decline_values[0],
            evidence_fingerprint=decline_values[1],
            declined_at=decline_values[2],
        )
        submitted_raw = values["submitted_at"]
        sent_raw = values["sent_at"]
        try:
            return cls(
                tenant_id=_persisted_string(values["tenant_id"], "HIRING_OFFER_PERSISTED_SCHEMA_INVALID"),
                offer_id=_persisted_string(values["offer_id"], "HIRING_OFFER_PERSISTED_SCHEMA_INVALID"),
                requisition_id=_persisted_string(values["requisition_id"], "HIRING_OFFER_PERSISTED_SCHEMA_INVALID"),
                candidate_id=_persisted_string(values["candidate_id"], "HIRING_OFFER_PERSISTED_SCHEMA_INVALID"),
                terms=terms,
                prepared_by_principal_id=_persisted_string(values["prepared_by_principal_id"], "HIRING_OFFER_PERSISTED_SCHEMA_INVALID"),
                created_at=_persisted_datetime(values["created_at"], "HIRING_OFFER_PERSISTED_SCHEMA_INVALID"),
                status=OfferStatus(_persisted_string(values["status"], "HIRING_OFFER_PERSISTED_SCHEMA_INVALID")),
                submitted_at=None if submitted_raw is None else _persisted_datetime(submitted_raw, "HIRING_OFFER_PERSISTED_SCHEMA_INVALID"),
                decision=decision,
                sent_at=None if sent_raw is None else _persisted_datetime(sent_raw, "HIRING_OFFER_PERSISTED_SCHEMA_INVALID"),
                acceptance=acceptance,
                decline_evidence=decline,
                revision=_persisted_integer(values["revision"], "HIRING_OFFER_PERSISTED_SCHEMA_INVALID"),
                schema=_persisted_string(values["schema"], "HIRING_OFFER_PERSISTED_SCHEMA_INVALID"),
                version=_persisted_string(values["version"], "HIRING_OFFER_PERSISTED_SCHEMA_INVALID"),
                fingerprint="" if legacy_decision_shape else stored_fingerprint,
            )
        except (TypeError, ValueError) as error:
            if isinstance(error, HiringLifecycleError):
                raise
            raise HiringLifecycleError("HIRING_OFFER_PERSISTED_SCHEMA_INVALID") from error

    def submit(self, *, actor_principal_id: str, submitted_at: datetime, expected_revision: int) -> "EmploymentOffer":
        if expected_revision != self.revision:
            raise HiringLifecycleError("HIRING_OFFER_REVISION_CONFLICT")
        if OfferStatus(self.status) is not OfferStatus.DRAFT or actor_principal_id != self.prepared_by_principal_id:
            raise HiringLifecycleError("HIRING_OFFER_SUBMISSION_NOT_ALLOWED")
        return EmploymentOffer(
            tenant_id=self.tenant_id, offer_id=self.offer_id, requisition_id=self.requisition_id,
            candidate_id=self.candidate_id, terms=self.terms,
            prepared_by_principal_id=self.prepared_by_principal_id, created_at=self.created_at,
            status=OfferStatus.SUBMITTED, submitted_at=submitted_at, revision=self.revision + 1,
        )

    def decide(self, decision: OfferDecision, *, expected_revision: int) -> "EmploymentOffer":
        if expected_revision != self.revision:
            raise HiringLifecycleError("HIRING_OFFER_REVISION_CONFLICT")
        if OfferStatus(self.status) is not OfferStatus.SUBMITTED:
            raise HiringLifecycleError("HIRING_OFFER_ONLY_SUBMITTED_CAN_BE_DECIDED")
        if decision.reviewed_revision is not None and decision.reviewed_revision != expected_revision:
            raise HiringLifecycleError("HIRING_OFFER_DECISION_REVISION_CONFLICT")
        if decision.actor_principal_id == self.prepared_by_principal_id:
            if not (
                decision.approval_mode == "OWNER_COMPENSATING_REVIEW"
                and self.tenant_id == WILSY_COMPANY_TENANT_ID
            ):
                raise HiringLifecycleError("HIRING_OFFER_MAKER_CHECKER_VIOLATION")
        elif decision.approval_mode != "INDEPENDENT_CHECKER":
            raise HiringLifecycleError("HIRING_OFFER_DECISION_MODE_INVALID")
        return EmploymentOffer(
            tenant_id=self.tenant_id, offer_id=self.offer_id, requisition_id=self.requisition_id,
            candidate_id=self.candidate_id, terms=self.terms,
            prepared_by_principal_id=self.prepared_by_principal_id, created_at=self.created_at,
            status=OfferStatus.APPROVED if decision.approved else OfferStatus.REJECTED,
            submitted_at=self.submitted_at, decision=decision, revision=self.revision + 1,
        )

    def send(self, *, actor_principal_id: str, sent_at: datetime, expected_revision: int) -> "EmploymentOffer":
        if expected_revision != self.revision:
            raise HiringLifecycleError("HIRING_OFFER_REVISION_CONFLICT")
        if OfferStatus(self.status) is not OfferStatus.APPROVED:
            raise HiringLifecycleError("HIRING_OFFER_MUST_BE_APPROVED_BEFORE_SEND")
        _required("offer_sender", actor_principal_id)
        if _aware(sent_at) >= self.terms.expires_at:
            raise HiringLifecycleError("HIRING_OFFER_EXPIRED_BEFORE_SEND")
        return EmploymentOffer(
            tenant_id=self.tenant_id, offer_id=self.offer_id, requisition_id=self.requisition_id,
            candidate_id=self.candidate_id, terms=self.terms,
            prepared_by_principal_id=self.prepared_by_principal_id, created_at=self.created_at,
            status=OfferStatus.SENT, submitted_at=self.submitted_at, decision=self.decision,
            sent_at=sent_at, revision=self.revision + 1,
        )

    def decline(self, evidence: OfferDeclineEvidence, *, expected_revision: int) -> "EmploymentOffer":
        if expected_revision != self.revision:
            raise HiringLifecycleError("HIRING_OFFER_REVISION_CONFLICT")
        if OfferStatus(self.status) is not OfferStatus.SENT:
            raise HiringLifecycleError("HIRING_OFFER_MUST_BE_SENT_BEFORE_DECLINE")
        if evidence.declined_at >= self.terms.expires_at:
            raise HiringLifecycleError("HIRING_OFFER_DECLINE_AFTER_EXPIRY")
        return EmploymentOffer(
            tenant_id=self.tenant_id, offer_id=self.offer_id, requisition_id=self.requisition_id,
            candidate_id=self.candidate_id, terms=self.terms,
            prepared_by_principal_id=self.prepared_by_principal_id, created_at=self.created_at,
            status=OfferStatus.DECLINED, submitted_at=self.submitted_at, decision=self.decision,
            sent_at=self.sent_at, decline_evidence=evidence, revision=self.revision + 1,
        )

    def expire(self, *, occurred_at: datetime, expected_revision: int) -> "EmploymentOffer":
        if expected_revision != self.revision:
            raise HiringLifecycleError("HIRING_OFFER_REVISION_CONFLICT")
        if self.status is not OfferStatus.SENT:
            raise HiringLifecycleError("HIRING_OFFER_MUST_BE_SENT_BEFORE_EXPIRY")
        if _aware(occurred_at) < self.terms.expires_at:
            raise HiringLifecycleError("HIRING_OFFER_NOT_YET_EXPIRED")
        return EmploymentOffer(
            tenant_id=self.tenant_id, offer_id=self.offer_id, requisition_id=self.requisition_id,
            candidate_id=self.candidate_id, terms=self.terms,
            prepared_by_principal_id=self.prepared_by_principal_id, created_at=self.created_at,
            status=OfferStatus.EXPIRED, submitted_at=self.submitted_at, decision=self.decision,
            sent_at=self.sent_at, revision=self.revision + 1,
        )

    def accept(self, evidence: OfferAcceptanceEvidence, *, expected_revision: int) -> "EmploymentOffer":
        if expected_revision != self.revision:
            raise HiringLifecycleError("HIRING_OFFER_REVISION_CONFLICT")
        if self.status is not OfferStatus.SENT:
            raise HiringLifecycleError("HIRING_OFFER_MUST_BE_SENT_BEFORE_ACCEPTANCE")
        if evidence.accepted_at >= self.terms.expires_at:
            raise HiringLifecycleError("HIRING_OFFER_ACCEPTANCE_AFTER_EXPIRY")
        return EmploymentOffer(
            tenant_id=self.tenant_id, offer_id=self.offer_id, requisition_id=self.requisition_id,
            candidate_id=self.candidate_id, terms=self.terms,
            prepared_by_principal_id=self.prepared_by_principal_id, created_at=self.created_at,
            status=OfferStatus.ACCEPTED, submitted_at=self.submitted_at, decision=self.decision,
            sent_at=self.sent_at, acceptance=evidence, revision=self.revision + 1,
        )


__all__ = [
    "VERSION", "SCHEMA", "HiringLifecycleError", "CandidateStage",
    "CandidateStageEvidence", "CandidateApplication", "OfferStatus",
    "OfferTerms", "OfferDecision", "OfferAcceptanceEvidence", "OfferDeclineEvidence", "EmploymentOffer",
]

# ARTIFACT: tools/eos/saas/domain/hiring_lifecycle.py
# VERSION: v1.1.5-LEGACY-FINGERPRINT-EXCLUSION
# AUTHORITY BOUNDARY: Domain invariants do not grant identity or authority; authenticated Python EOS tenant policy remains authoritative.
# TENANT POSTURE: Exact tenant isolation; Owner compensating review is limited to the canonical WILSY employer tenant.
# FAIL-CLOSED POSTURE: Invalid approval mode, revision mismatch, cross-tenant compensating review, and maker-checker violations are rejected.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; this domain creates no payment, payroll, release, or settlement authority.
# END OF WILSY OS SOVEREIGN ARTIFACT
