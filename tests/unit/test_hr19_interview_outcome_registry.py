"""TITLE: WILSY HR19 immutable interview outcome and checker regression.
VERSION: v1.1.0-REFERENCE-EVIDENCE-BOUND-SELECTION
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Verify distinct reviewer recommendations, independent selection,
    disagreement and immutable event readback under tenant scope.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr19_interview_outcome_registry.py
COLLABORATION / OWNERSHIP: InterviewOutcomeRegistry canonical transaction source.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.1.0-REFERENCE-EVIDENCE-BOUND-SELECTION verifies reference-evidence digest binding and tamper rejection.
CHANGELOG: v1.0.0-HR19-REVIEWER-CHECKER-CONTRACT exercises duplicate scorer,
    replay, missing panel, maker-checker and source tampering rejection.
COMPLIANCE: AGENTS.md; POPIA section 19.
SECURITY / PRIVACY POSTURE: Only opaque synthetic scorecard IDs; no applicant PII.
TENANT BOUNDARY: Exact tenant read and event keys.
AUTHORITY BOUNDARY: Registry tests; authenticated IAM tests separately required.
FINANCIAL AUTHORITY BOUNDARY: No settlement or offer authorization.
"""
from __future__ import annotations

from copy import deepcopy

import pytest

from tools.eos.saas.hr.interview_outcome_registry import (
    InterviewOutcomeRegistry, InterviewOutcomeConflict, InterviewOutcomeError,
)


class Collection:
    """Minimal strict in-transaction source, never a fake authority service."""

    def __init__(self):
        """Initialize empty in-memory Mongo-shaped rows."""
        self.rows = []

    def create_index(self, *args, **kwargs):
        """Accept declared deterministic tenant indexes."""
        assert args and kwargs.get("name")

    def find_one(self, query, *, session):
        """Find only rows matching every exact source predicate."""
        assert session is not None
        return next((deepcopy(r) for r in self.rows if all(
            r.get(k) == v for k, v in query.items()
        )), None)

    def insert_one(self, row, *, session):
        """Persist a copy so mutation of receipts cannot change evidence."""
        assert session is not None
        self.rows.append(deepcopy(row))

    def find(self, query, *, session):
        """Return all and only exact interview/reviewer source records."""
        assert session is not None
        return [deepcopy(r) for r in self.rows if all(
            r.get(k) == v for k, v in query.items()
        )]


def sources():
    """Provide isolated exact-tenant outcome and immutable event collections."""
    a, b, c = Collection(), Collection(), Collection()
    InterviewOutcomeRegistry.ensure_indexes(a, b, c)
    return InterviewOutcomeRegistry(a, b, c), a, b, c, object()


def recommendation(registry, session, reviewer, outcome, *, key=None, interview="IVS-A"):
    """Persist one synthetic independent current reviewer assessment."""
    return registry.recommend(
        tenant_id="tenant-A", interview_id=interview,
        candidate_id="CND-A", interview_revision=5, candidate_revision=3,
        reviewer_principal_id=reviewer, scorecard_id="ISC-" + reviewer,
        scorecard_fingerprint="a" * 128,
        recommendation=outcome, reason_code="competency-evidence-recorded",
        idempotency_key=key or "review-" + reviewer,
        session=session,
    )


def decision(registry, session, *, checker="hr-director", reviewers=None, key="decide-1"):
    """Submit a separate HR Director source decision without candidate transition."""
    return registry.decide(
        tenant_id="tenant-A", interview_id="IVS-A", candidate_id="CND-A",
        candidate_revision=4, selector_principal_id=checker,
        panel_principal_ids=reviewers or ["manager-1", "manager-2"],
        decision="APPROVE", reason_code="approved-evidence-panel",
        selection_evidence_reference="candidate-evidence://EVD-A/VER-A",
        selection_evidence_fingerprint="c" * 128,
        idempotency_key=key, session=session,
    )


def test_two_reviewer_disagreement_and_independent_decision_readback():
    """Compare reviewer evidence and preserve dissent as a distinct fact."""
    registry, reviews, selections, events, tx = sources()
    first = recommendation(registry, tx, "manager-1", "ADVANCE")
    second = recommendation(registry, tx, "manager-2", "HOLD")
    assert first == recommendation(registry, tx, "manager-1", "ADVANCE")
    assert len(reviews.rows) == 2
    assert {r["reviewer_principal_id"] for r in registry.panel(
        tenant_id="tenant-A", interview_id="IVS-A", session=tx,
    )} == {"manager-1", "manager-2"}
    verdict = decision(registry, tx)
    assert verdict["decision"] == "APPROVE"
    assert verdict["panel_disagreement"] is True
    assert verdict == decision(registry, tx)
    assert verdict == registry.get_selection(
        tenant_id="tenant-A", interview_id="IVS-A", session=tx,
    )
    assert len(selections.rows) == 1 and len(events.rows) == 3
    with pytest.raises(InterviewOutcomeConflict, match="DIVERGENT_REPLAY"):
        decision(registry, tx, key="review-manager-1")


def test_missing_panel_and_self_checker_are_denied():
    """Never approve before all interviewers submit or by their own reviewer."""
    registry, reviews, selections, events, tx = sources()
    recommendation(registry, tx, "manager-1", "ADVANCE")
    with pytest.raises(InterviewOutcomeConflict, match="INCOMPLETE"):
        decision(registry, tx)
    recommendation(registry, tx, "manager-2", "ADVANCE")
    with pytest.raises(InterviewOutcomeConflict, match="INDEPENDENCE"):
        decision(registry, tx, checker="manager-1")
    assert not selections.rows


def test_reused_scorecard_and_tampered_selection_are_rejected():
    """No candidate scorecard evidence may be recycled or silently edited."""
    registry, reviews, selections, events, tx = sources()
    recommendation(registry, tx, "manager-1", "ADVANCE")
    with pytest.raises(InterviewOutcomeConflict, match="SCORECARD_ALREADY_BOUND"):
        recommendation(registry, tx, "manager-1", "ADVANCE", interview="IVS-B", key="other-interview")
    recommendation(registry, tx, "manager-2", "ADVANCE")
    decision(registry, tx)
    selections.rows[0]["decision"] = "REJECT"
    with pytest.raises(InterviewOutcomeError, match="FINGERPRINT_MISMATCH"):
        registry.get_selection(tenant_id="tenant-A", interview_id="IVS-A", session=tx)


def test_other_tenant_cannot_see_reviewers_or_selection():
    """Cross-tenant absence remains non-enumerating."""
    registry, reviews, selections, events, tx = sources()
    recommendation(registry, tx, "manager-1", "ADVANCE")
    assert registry.panel(
        tenant_id="tenant-B", interview_id="IVS-A", session=tx,
    ) == []


def test_sole_hr_director_can_record_separate_decision_after_own_one_person_interview():
    """A sole office-holder may make the distinct selection decision on own panel evidence."""
    registry, reviews, selections, events, tx = sources()
    recommendation(registry, tx, "hr-director", "ADVANCE")
    verdict = registry.decide(
        tenant_id="tenant-A", interview_id="IVS-A", candidate_id="CND-A",
        candidate_revision=4, selector_principal_id="hr-director",
        panel_principal_ids=["hr-director"], decision="APPROVE",
        reason_code="sole-director-reviewed-panel",
        authority_basis="SOLE_HR_DIRECTOR",
        selection_evidence_reference="candidate-evidence://EVD-A/VER-A",
        selection_evidence_fingerprint="c" * 128,
        idempotency_key="sole-director-decision", session=tx,
    )
    assert verdict["decision"] == "APPROVE"
    assert verdict["authority_basis"] == "SOLE_HR_DIRECTOR"
    assert verdict["selection_evidence_reference"] == "candidate-evidence://EVD-A/VER-A"
    assert verdict["selection_evidence_fingerprint"] == "c" * 128
    assert registry.get_selection(
        tenant_id="tenant-A", interview_id="IVS-A", session=tx,
    ) == verdict
    assert len(selections.rows) == 1 and len(events.rows) == 2


def test_single_office_holder_basis_is_fingerprinted_and_tamper_evident():
    """The office-holder basis is part of immutable selection source evidence."""
    registry, reviews, selections, events, tx = sources()
    recommendation(registry, tx, "hr-director", "ADVANCE")
    registry.decide(
        tenant_id="tenant-A", interview_id="IVS-A", candidate_id="CND-A",
        candidate_revision=4, selector_principal_id="hr-director",
        panel_principal_ids=["hr-director"], decision="APPROVE",
        reason_code="sole-director-reviewed-panel",
        authority_basis="SOLE_HR_DIRECTOR",
        idempotency_key="sole-director-decision", session=tx,
    )
    selections.rows[0]["authority_basis"] = "INDEPENDENT_HR_DIRECTOR"
    with pytest.raises(InterviewOutcomeError, match="FINGERPRINT_MISMATCH"):
        registry.get_selection(tenant_id="tenant-A", interview_id="IVS-A", session=tx)


def test_multi_director_governance_still_requires_distinct_selector():
    """A sole-office-holder exception cannot weaken multi-director separation."""
    registry, reviews, selections, events, tx = sources()
    recommendation(registry, tx, "hr-director", "ADVANCE")
    with pytest.raises(InterviewOutcomeConflict, match="INDEPENDENCE"):
        registry.decide(
            tenant_id="tenant-A", interview_id="IVS-A", candidate_id="CND-A",
            candidate_revision=4, selector_principal_id="hr-director",
            panel_principal_ids=["hr-director"], decision="APPROVE",
            reason_code="director-review", authority_basis="INDEPENDENT_HR_DIRECTOR",
            selection_evidence_reference="candidate-evidence://EVD-A/VER-A",
            selection_evidence_fingerprint="c" * 128,
            idempotency_key="multi-director-decision", session=tx,
        )




def test_selection_approval_fingerprint_binds_reference_evidence_revision():
    """A decision cannot be replayed against substituted reference evidence."""
    registry, reviews, selections, events, tx = sources()
    recommendation(registry, tx, "manager-1", "ADVANCE")
    recommendation(registry, tx, "manager-2", "ADVANCE")
    verdict = decision(registry, tx)
    assert verdict["selection_evidence_reference"] == "candidate-evidence://EVD-A/VER-A"
    selections.rows[0]["selection_evidence_fingerprint"] = "d" * 128
    with pytest.raises(InterviewOutcomeError, match="FINGERPRINT_MISMATCH"):
        registry.get_selection(tenant_id="tenant-A", interview_id="IVS-A", session=tx)


def test_selection_rejects_malformed_reference_evidence_fingerprint():
    """Selection cannot be issued without a canonical evidence digest."""
    registry, reviews, selections, events, tx = sources()
    recommendation(registry, tx, "manager-1", "ADVANCE")
    recommendation(registry, tx, "manager-2", "ADVANCE")
    with pytest.raises(InterviewOutcomeError, match="EVIDENCE_FINGERPRINT_INVALID"):
        registry.decide(
            tenant_id="tenant-A", interview_id="IVS-A", candidate_id="CND-A",
            candidate_revision=4, selector_principal_id="hr-director",
            panel_principal_ids=["manager-1", "manager-2"], decision="APPROVE",
            reason_code="approved-evidence-panel",
            selection_evidence_reference="candidate-evidence://EVD-A/VER-A",
            selection_evidence_fingerprint="not-a-digest",
            idempotency_key="bad-evidence-decision", session=tx,
        )

# ARTIFACT: tests/unit/test_hr19_interview_outcome_registry.py
# VERSION: v1.1.0-REFERENCE-EVIDENCE-BOUND-SELECTION
# AUTHORITY BOUNDARY: No invented IAM grant or candidate stage mutation.
# TENANT POSTURE: Exact-scope source and replay denial.
# FAIL-CLOSED POSTURE: Missing review, self-checker and tampering reject.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
