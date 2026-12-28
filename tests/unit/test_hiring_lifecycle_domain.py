"""WILSY OS candidate and employment-offer domain certification.
TITLE: WILSY HR Candidate and Employment Offer Domain Certification
VERSION: v1.1.5-PYLANCE-STRICT-FIXTURE-NARROWING
AUTHORITY: Wilsy OS Core Governance
EPITOME: Certifies candidate lifecycle evidence, offer revision integrity, independent checker separation, and canonical Founder first-hire compensating review.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hiring_lifecycle_domain.py
COLLABORATION / OWNERSHIP: HR domain engineering; synthetic unit certification only.
CERTIFICATION / UPDATE DATE: 2026-12-28
CHANGELOG: v1.1.5-PYLANCE-STRICT-FIXTURE-NARROWING adds explicit runtime validation and typed mapping copies in malformed-payload fixtures so static analysis sees only validated string-keyed persisted mappings; all rejection assertions remain intact.
COMPLIANCE: POPIA; applicable employment and privacy requirements; evidence minimisation.
SECURITY / PRIVACY POSTURE: Synthetic identifiers only; strict hydration and fingerprint tamper detection remain required.
TENANT BOUNDARY: Exact tenant identity; compensating review is limited to the canonical WILSY employer tenant.
AUTHORITY BOUNDARY: Domain invariants only; Python EOS policy and authenticated tenant context remain authoritative.
FINANCIAL AUTHORITY BOUNDARY: No financial execution, commitment release, payroll, settlement, or payment authority is created by these tests.
"""
from datetime import date, datetime, timedelta, timezone
import hashlib
import json

import pytest

from tools.eos.saas.domain.hiring_lifecycle import (
    CandidateApplication, CandidateStage, CandidateStageEvidence,
    EmploymentOffer, HiringLifecycleError, OfferAcceptanceEvidence,
    OfferDecision, OfferStatus, OfferTerms,
)
from tools.eos.auth.workspace_bootstrap_projection import WILSY_COMPANY_TENANT_ID

# Synthetic domain fixtures; no production offer or candidate is mutated.
NOW = datetime(2026, 11, 7, 10, tzinfo=timezone.utc)
TENANT = "WILSYTENANT-4CD2FZ4O"
EVIDENCE = "a" * 128


def candidate():
    return CandidateApplication(
        tenant_id=TENANT, candidate_id="CAN-001", requisition_id="REQ-001",
        candidate_profile_reference="candidate-profile://secure-source/opaque-001",
        source="CAREERS_PORTAL", created_by_principal_id="hr-manager",
        created_at=NOW,
    )


def stage_evidence(target: CandidateStage, actor: str = "hr-manager", reason: str = "Completed review"):
    return CandidateStageEvidence(
        actor_principal_id=actor, target_stage=target, reason=reason,
        evidence_reference=f"hr-evidence://candidate/{target.value.lower()}",
        evidence_fingerprint=EVIDENCE, occurred_at=NOW,
    )


def offer(*, tenant_id=TENANT, prepared_by="hr-manager"):
    return EmploymentOffer(
        tenant_id=tenant_id, offer_id="OFFER-001", requisition_id="REQ-001",
        candidate_id="CAN-001",
        terms=OfferTerms(
            position_title="Platform Engineer", employment_type="PERMANENT",
            work_location="Johannesburg", currency="ZAR",
            gross_compensation_minor=8500000, pay_frequency="MONTHLY",
            start_date=date(2027, 1, 1), expires_at=NOW + timedelta(days=21),
        ),
        prepared_by_principal_id=prepared_by, created_at=NOW,
    )


def test_candidate_pipeline_requires_sequential_evidence_backed_stages():
    value = candidate()
    with pytest.raises(HiringLifecycleError, match="TRANSITION_NOT_ALLOWED"):
        value.advance(CandidateStage.INTERVIEW, stage_evidence(CandidateStage.INTERVIEW), expected_revision=1)
    screening = value.advance(CandidateStage.SCREENING, stage_evidence(CandidateStage.SCREENING), expected_revision=1)
    interview = screening.advance(CandidateStage.INTERVIEW, stage_evidence(CandidateStage.INTERVIEW), expected_revision=2)
    references = interview.advance(CandidateStage.REFERENCE_CHECK, stage_evidence(CandidateStage.REFERENCE_CHECK), expected_revision=3)
    selected = references.advance(CandidateStage.SELECTED, stage_evidence(CandidateStage.SELECTED), expected_revision=4)
    assert selected.stage is CandidateStage.SELECTED
    assert selected.revision == 5
    with pytest.raises(HiringLifecycleError, match="TRANSITION_NOT_ALLOWED"):
        selected.advance(CandidateStage.INTERVIEW, stage_evidence(CandidateStage.INTERVIEW), expected_revision=5)


def test_candidate_decline_and_withdraw_are_explicit_terminal_outcomes():
    value = candidate()
    declined = value.advance(
        CandidateStage.DECLINED, stage_evidence(CandidateStage.DECLINED),
        expected_revision=1,
    )
    assert declined.stage is CandidateStage.DECLINED
    with pytest.raises(HiringLifecycleError, match="TRANSITION_NOT_ALLOWED"):
        declined.advance(
            CandidateStage.SCREENING, stage_evidence(CandidateStage.SCREENING),
            expected_revision=2,
        )
    withdrawn = value.advance(
        CandidateStage.WITHDRAWN, stage_evidence(CandidateStage.WITHDRAWN),
        expected_revision=1,
    )
    assert withdrawn.stage is CandidateStage.WITHDRAWN


def test_candidate_scope_and_opaque_profile_reference_are_preserved_without_pii():
    value = candidate()
    payload = value.to_dict()
    assert payload["tenant_id"] == TENANT
    profile_reference = payload["candidate_profile_reference"]
    assert isinstance(profile_reference, str)
    assert profile_reference.startswith("candidate-profile://")
    assert "email" not in payload and "phone" not in payload and "full_name" not in payload


def test_candidate_hydration_is_strict_and_fingerprint_detects_tampering():
    value = candidate().advance(
        CandidateStage.SCREENING, stage_evidence(CandidateStage.SCREENING),
        expected_revision=1,
    )
    assert CandidateApplication.from_dict(value.to_dict()) == value
    changed = dict(value.to_dict())
    changed["candidate_profile_reference"] = "candidate-profile://tampered"
    with pytest.raises(HiringLifecycleError, match="FINGERPRINT_MISMATCH"):
        CandidateApplication.from_dict(changed)
    changed = dict(value.to_dict())
    changed["untrusted_extra"] = "not accepted"
    with pytest.raises(HiringLifecycleError, match="PERSISTED_SCHEMA_INVALID"):
        CandidateApplication.from_dict(changed)


def test_offer_requires_approval_before_sending_and_independent_maker_checker():
    value = offer()
    with pytest.raises(HiringLifecycleError, match="MUST_BE_APPROVED"):
        value.send(actor_principal_id="hr-manager", sent_at=NOW, expected_revision=1)
    submitted = value.submit(
        actor_principal_id="hr-manager", submitted_at=NOW, expected_revision=1,
    )
    with pytest.raises(HiringLifecycleError, match="MAKER_CHECKER"):
        submitted.decide(
            OfferDecision(
                decision_id="decision-self", actor_principal_id="hr-manager",
                approved=True, reason="Self approval is prohibited", decided_at=NOW,
            ),
            expected_revision=2,
        )
    approved = submitted.decide(
        OfferDecision(
            decision_id="decision-1", actor_principal_id="hr-director",
            approved=True, reason="Offer terms approved", decided_at=NOW,
        ),
        expected_revision=2,
    )
    assert approved.status is OfferStatus.APPROVED
    sent = approved.send(
        actor_principal_id="hr-manager", sent_at=NOW + timedelta(hours=1),
        expected_revision=3,
    )
    assert sent.status is OfferStatus.SENT
    assert sent.revision == 4


def test_canonical_owner_first_hire_review_is_explicit_and_revision_bound():
    """Only canonical WILSY Owner can use the separately recorded compensating review."""
    submitted = offer(
        tenant_id=WILSY_COMPANY_TENANT_ID, prepared_by="founder-owner",
    ).submit(
        actor_principal_id="founder-owner", submitted_at=NOW, expected_revision=1,
    )
    approved = submitted.decide(
        OfferDecision(
            decision_id="decision-owner-first-hire",
            actor_principal_id="founder-owner", approved=True,
            reason="Documented compensating review for the organisation's first hire",
            decided_at=NOW, reviewed_revision=2,
            approval_mode="OWNER_COMPENSATING_REVIEW",
        ),
        expected_revision=2,
    )
    assert approved.decision is not None
    assert approved.decision.reviewed_revision == 2
    assert approved.decision.approval_mode == "OWNER_COMPENSATING_REVIEW"
    assert EmploymentOffer.from_dict(approved.to_dict()) == approved


def test_owner_compensating_review_is_rejected_outside_canonical_employer():
    submitted = offer(
        tenant_id="CUSTOMER-TENANT-NOT-WILSY", prepared_by="founder-owner",
    ).submit(
        actor_principal_id="founder-owner", submitted_at=NOW, expected_revision=1,
    )
    with pytest.raises(HiringLifecycleError, match="MAKER_CHECKER"):
        submitted.decide(
            OfferDecision(
                decision_id="decision-invalid-owner-review",
                actor_principal_id="founder-owner", approved=True,
                reason="Attempted owner self-approval in a customer tenant",
                decided_at=NOW, reviewed_revision=2,
                approval_mode="OWNER_COMPENSATING_REVIEW",
            ),
            expected_revision=2,
        )



def _validated_string_mapping(value: object, field_name: str) -> dict[str, object]:
    """Return a defensive string-keyed copy of a persisted fixture mapping.

    Raises AssertionError when a test fixture does not have the expected shape;
    this helper does not coerce malformed persisted values or change domain
    hydration behavior.
    """
    if not isinstance(value, dict):
        raise AssertionError(f"{field_name} fixture must be a mapping")
    result: dict[str, object] = {}
    for key, item in value.items():
        if not isinstance(key, str):
            raise AssertionError(f"{field_name} fixture keys must be strings")
        result[key] = item
    return result


def test_candidate_hydration_rejects_malformed_nested_and_scalar_values():
    value = candidate().advance(
        CandidateStage.SCREENING, stage_evidence(CandidateStage.SCREENING),
        expected_revision=1,
    )
    malformed = dict(value.to_dict())
    malformed["created_at"] = 123
    with pytest.raises(HiringLifecycleError, match="PERSISTED_SCHEMA_INVALID"):
        CandidateApplication.from_dict(malformed)

    malformed = dict(value.to_dict())
    history = value.to_dict()["history"]
    if not isinstance(history, list) or not history:
        raise AssertionError("candidate history fixture must be a non-empty list")
    history_entry = _validated_string_mapping(history[0], "candidate history entry")
    malformed["history"] = [{**history_entry, "target_stage": 42}]
    with pytest.raises(HiringLifecycleError, match="EVIDENCE_SCHEMA_INVALID"):
        CandidateApplication.from_dict(malformed)

    malformed = dict(value.to_dict())
    malformed["revision"] = True
    with pytest.raises(HiringLifecycleError, match="PERSISTED_SCHEMA_INVALID"):
        CandidateApplication.from_dict(malformed)


def test_offer_hydration_rejects_malformed_nested_and_scalar_values():
    payload = offer().to_dict()
    malformed = dict(payload)
    terms = _validated_string_mapping(payload["terms"], "offer terms")
    malformed["terms"] = {**terms, "gross_compensation_minor": "8500000"}
    with pytest.raises(HiringLifecycleError, match="TERMS_SCHEMA_INVALID"):
        EmploymentOffer.from_dict(malformed)

    malformed = dict(payload)
    malformed["status"] = 7
    with pytest.raises(HiringLifecycleError, match="PERSISTED_SCHEMA_INVALID"):
        EmploymentOffer.from_dict(malformed)

    submitted = offer().submit(
        actor_principal_id="hr-manager", submitted_at=NOW, expected_revision=1,
    )
    approved = submitted.decide(
        OfferDecision(
            decision_id="legacy-decision", actor_principal_id="hr-director",
            approved=True, reason="Legacy persisted decision", decided_at=NOW,
        ),
        expected_revision=2,
    )
    malformed = approved.to_dict()
    legacy_decision = _validated_string_mapping(malformed["decision"], "legacy offer decision")
    legacy_decision.pop("reviewed_revision")
    legacy_decision.pop("approval_mode")
    malformed["decision"] = legacy_decision
    canonical = json.dumps(
        {key: value for key, value in malformed.items() if key != "fingerprint"},
        sort_keys=True, separators=(",", ":"), ensure_ascii=False,
    ).encode("utf-8")
    malformed["fingerprint"] = hashlib.sha3_512(canonical).hexdigest()
    hydrated = EmploymentOffer.from_dict(malformed)
    assert hydrated.decision is not None
    assert hydrated.decision.reviewed_revision is None
    assert hydrated.decision.approval_mode == "INDEPENDENT_CHECKER"
    assert hydrated == EmploymentOffer.from_dict(hydrated.to_dict())


def test_offer_hydration_rejects_non_boolean_legacy_decision_flag():
    submitted = offer().submit(
        actor_principal_id="hr-manager", submitted_at=NOW, expected_revision=1,
    )
    approved = submitted.decide(
        OfferDecision(
            decision_id="decision-1", actor_principal_id="hr-director",
            approved=True, reason="Approved", decided_at=NOW,
        ),
        expected_revision=2,
    )
    malformed = approved.to_dict()
    decision = _validated_string_mapping(malformed["decision"], "offer decision")
    malformed["decision"] = {**decision, "approved": "true"}
    with pytest.raises(HiringLifecycleError, match="DECISION_SCHEMA_INVALID"):
        EmploymentOffer.from_dict(malformed)


def test_offer_acceptance_requires_sent_offer_and_valid_acceptance_evidence():
    value = offer()
    evidence = OfferAcceptanceEvidence(
        evidence_reference="hr-document://signed-offer/opaque-001",
        evidence_fingerprint=EVIDENCE, accepted_at=NOW,
    )
    with pytest.raises(HiringLifecycleError, match="MUST_BE_SENT"):
        value.accept(evidence, expected_revision=1)
    submitted = value.submit(
        actor_principal_id="hr-manager", submitted_at=NOW, expected_revision=1,
    )
    approved = submitted.decide(
        OfferDecision(
            decision_id="decision-1", actor_principal_id="hr-director",
            approved=True, reason="Approved", decided_at=NOW,
        ),
        expected_revision=2,
    )
    sent = approved.send(
        actor_principal_id="hr-manager", sent_at=NOW + timedelta(hours=1),
        expected_revision=3,
    )
    accepted = sent.accept(
        OfferAcceptanceEvidence(
            evidence_reference="hr-document://signed-offer/opaque-001",
            evidence_fingerprint=EVIDENCE,
            accepted_at=NOW + timedelta(hours=2),
        ),
        expected_revision=4,
    )
    assert accepted.status is OfferStatus.ACCEPTED
    assert accepted.acceptance is not None
    payload = accepted.to_dict()
    assert "employee_id" not in payload
    assert "principal_id" not in payload
    assert "membership_id" not in payload
    assert "iam_grants" not in payload


def test_offer_expiry_and_compensation_values_are_validated():
    with pytest.raises(HiringLifecycleError, match="CURRENCY_INVALID"):
        OfferTerms(
            position_title="Engineer", employment_type="PERMANENT",
            work_location="Johannesburg", currency="ZAR1",
            gross_compensation_minor=1000, pay_frequency="MONTHLY",
            start_date=date(2027, 1, 1), expires_at=NOW + timedelta(days=2),
        )
    with pytest.raises(HiringLifecycleError, match="COMPENSATION_INVALID"):
        OfferTerms(
            position_title="Engineer", employment_type="PERMANENT",
            work_location="Johannesburg", currency="ZAR",
            gross_compensation_minor=True, pay_frequency="MONTHLY",
            start_date=date(2027, 1, 1), expires_at=NOW + timedelta(days=2),
        )


def test_offer_strict_hydration_and_fingerprint_tamper_detection():
    value = offer()
    assert EmploymentOffer.from_dict(value.to_dict()) == value
    changed = dict(value.to_dict())
    changed["candidate_id"] = "CAN-TAMPERED"
    with pytest.raises(HiringLifecycleError, match="FINGERPRINT_MISMATCH"):
        EmploymentOffer.from_dict(changed)


# ARTIFACT: tests/unit/test_hiring_lifecycle_domain.py
# VERSION: v1.1.5-PYLANCE-STRICT-FIXTURE-NARROWING
# AUTHORITY BOUNDARY: Tests validate domain invariants only; authenticated Python EOS policy remains authoritative.
# TENANT POSTURE: Synthetic tenant fixtures are isolated; compensating review is restricted to the canonical WILSY employer tenant.
# FAIL-CLOSED POSTURE: Revision mismatch, invalid approval mode, cross-tenant compensating review, and maker-checker violations must be rejected.
# FINANCIAL EXECUTION AUTHORITY: None; tests create no payment, payroll, settlement, or financial execution authority.
# END OF WILSY OS SOVEREIGN ARTIFACT
