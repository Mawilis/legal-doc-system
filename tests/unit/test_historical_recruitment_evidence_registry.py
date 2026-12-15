"""TITLE: WILSY OS historical recruitment evidence registry contract tests.
VERSION: v1.0.0-HISTORICAL-EVIDENCE-SUPPLEMENTATION
AUTHORITY: WILSY OS Core Governance.
EPITOME: Certifies reason-bound historical supplementation, custody gating,
         maker-checker approval, stale-source denial and lifecycle preservation.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_historical_recruitment_evidence_registry.py
COLLABORATION / OWNERSHIP: Historical recruitment evidence registry and HR EOS
    transport; tests use isolated in-memory collection doubles only.
CERTIFICATION / UPDATE DATE: 2026-12-15.
CHANGELOG: v1.0.0-HISTORICAL-EVIDENCE-SUPPLEMENTATION covers historical dates,
    custody-required submission, independent approval and unchanged candidate
    stage/revision semantics.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic identifiers only; no applicant PII,
    credentials or binary document bytes.
TENANT BOUNDARY: All fixtures use exact synthetic tenant scope.
AUTHORITY BOUNDARY: Tests prove registry behavior and grant no IAM authority.
FINANCIAL AUTHORITY BOUNDARY: No financial execution or settlement authority.
"""
from datetime import date

import pytest

from tools.eos.saas.hr.historical_recruitment_evidence_registry import (
    HistoricalEvidenceConflict,
    HistoricalRecruitmentEvidenceRegistry,
)


class _Cursor:
    def __init__(self, rows):
        self.rows = rows

    def sort(self, field, direction):
        self.rows.sort(key=lambda row: row[field])
        return self

    def __iter__(self):
        return iter(self.rows)


class _Collection:
    def __init__(self):
        self.rows = []

    def create_index(self, *args, **kwargs):
        return kwargs.get("name", "index")

    def find_one(self, query, session=None):
        for row in self.rows:
            if all(row.get(key) == value for key, value in query.items()):
                return dict(row)
        return None

    def insert_one(self, row, session=None):
        self.rows.append(dict(row))

    def find(self, query, session=None):
        return _Cursor([dict(row) for row in self.rows if all(row.get(key) == value for key, value in query.items())])

    def update_one(self, query, changes, session=None):
        for row in self.rows:
            if all(row.get(key) == value for key, value in query.items()):
                row.update(changes["$set"])
                return type("Result", (), {"matched_count": 1})()
        return type("Result", (), {"matched_count": 0})()


def _registry():
    return HistoricalRecruitmentEvidenceRegistry(_Collection(), _Collection())


def _create(registry):
    return registry.create(
        tenant_id="tenant-a", candidate_id="CND-001", candidate_stage="INTERVIEW",
        candidate_revision=4, operation="SUPPLEMENT",
        reason="The original screening assessment was omitted from the historical custody pack.",
        historical_assessment_date=date(2026, 10, 20),
        prepared_by_principal_id="principal-maker", evidence_id="EVD-" + "A" * 32,
        evidence_version_id="VER-" + "B" * 32, predecessor_evidence_id=None,
        predecessor_evidence_version_id=None, idempotency_key="create-1", session=object(),
    )


def test_historical_supplement_is_reason_bound_and_does_not_change_candidate_snapshot():
    registry = _registry()
    draft = _create(registry)
    assert draft["status"] == "DRAFT"
    assert draft["candidate_stage"] == "INTERVIEW"
    assert draft["candidate_revision"] == 4
    assert draft["historical_assessment_date"] == "2026-10-20"
    assert draft["prepared_at"] != draft["historical_assessment_date"]


def test_maker_checker_and_stale_source_are_fail_closed():
    registry = _registry()
    draft = _create(registry)
    with pytest.raises(HistoricalEvidenceConflict, match="SUBMIT_AUTHORITY_DENIED"):
        registry.transition(
            tenant_id="tenant-a", candidate_id="CND-001", amendment_id=draft["amendment_id"],
            action="SUBMIT", expected_revision=1, actor_principal_id="principal-maker",
            reason="Submit the custody-backed historical record.", idempotency_key="submit-1",
            current_stage="INTERVIEW", current_revision=4, evidence_registered=False,
            session=object(),
        )

    submitted = registry.transition(
        tenant_id="tenant-a", candidate_id="CND-001", amendment_id=draft["amendment_id"],
        action="SUBMIT", expected_revision=1, actor_principal_id="principal-maker",
        reason="Submit the custody-backed historical record.", idempotency_key="submit-2",
        current_stage="INTERVIEW", current_revision=4, evidence_registered=True,
        session=object(),
    )
    with pytest.raises(HistoricalEvidenceConflict, match="INDEPENDENT_CHECKER_REQUIRED"):
        registry.transition(
            tenant_id="tenant-a", candidate_id="CND-001", amendment_id=draft["amendment_id"],
            action="APPROVE", expected_revision=submitted["revision"], actor_principal_id="principal-maker",
            reason="Approve the historical record.", idempotency_key="approve-1",
            current_stage="INTERVIEW", current_revision=4, evidence_registered=True,
            session=object(),
        )
    approved = registry.transition(
        tenant_id="tenant-a", candidate_id="CND-001", amendment_id=draft["amendment_id"],
        action="APPROVE", expected_revision=submitted["revision"], actor_principal_id="principal-checker",
        reason="Independent review confirms the custody and correction basis.", idempotency_key="approve-2",
        current_stage="INTERVIEW", current_revision=4, evidence_registered=True,
        session=object(),
    )
    assert approved["status"] == "APPROVED"
    with pytest.raises(HistoricalEvidenceConflict, match="SOURCE_STALE"):
        registry.transition(
            tenant_id="tenant-a", candidate_id="CND-001", amendment_id=draft["amendment_id"],
            action="APPROVE", expected_revision=approved["revision"], actor_principal_id="principal-checker",
            reason="Replay against a changed candidate revision.", idempotency_key="approve-3",
            current_stage="REFERENCE_CHECK", current_revision=5, evidence_registered=True,
            session=object(),
        )


# ARTIFACT: test_historical_recruitment_evidence_registry.py
# VERSION: v1.0.0-HISTORICAL-EVIDENCE-SUPPLEMENTATION
# AUTHORITY BOUNDARY: Test evidence only; no runtime or IAM authority.
# TENANT POSTURE: Synthetic exact-tenant fixtures.
# FAIL-CLOSED POSTURE: Missing custody, self-approval and stale source fail tests.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no financial action here.
# END OF WILSY OS SOVEREIGN ARTIFACT
