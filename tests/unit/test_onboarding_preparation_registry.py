"""TITLE: WILSY HR11 governed onboarding preparation unit tests.
VERSION: v1.0.0-HR11-NONADMISSION-CERT
AUTHORITY: WILSY OS Core Governance.
EPITOME: Verify non-employment preparation truth, immutable operational
         attestations, tenant isolation, idempotency and admission blocking.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_onboarding_preparation_registry.py
COLLABORATION / OWNERSHIP: Python onboarding preparation registry tests.
CERTIFICATION / UPDATE DATE: 2026-11-29.
CHANGELOG:
  v1.0.0-HR11-NONADMISSION-CERT — Tests source replay, task CAS, protected
  gates and no false employee, IAM or payroll admission state.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Fictional IDs, no personally identifiable data.
TENANT BOUNDARY: Every registry operation includes tenant and offer.
AUTHORITY BOUNDARY: No actual offer acceptance or admission.
FINANCIAL AUTHORITY BOUNDARY: No payroll or payments.
"""
from __future__ import annotations

from copy import deepcopy
from types import SimpleNamespace

import pytest

from tools.eos.saas.hr.onboarding_preparation_registry import (
    PREPARATION_TASKS, ADMISSION_GATES,
    OnboardingPreparationRegistry, OnboardingPreparationConflict,
    OnboardingPreparationError, OnboardingPreparationNotFound,
)


class _Collection:
    """Mongo-shaped exact-predicate and CAS double for isolated unit contracts."""

    def __init__(self):
        self.rows = []
        self.indexes = []

    def create_index(self, fields, **kwargs):
        self.indexes.append((fields, kwargs))

    def insert_one(self, value, *, session):
        assert session is not None
        self.rows.append(deepcopy(value))

    def find_one(self, predicate, *, session):
        assert session is not None
        return next((deepcopy(row) for row in self.rows if all(
            row.get(key) == value for key, value in predicate.items()
        )), None)

    def replace_one(self, predicate, replacement, *, session):
        assert session is not None
        for index, row in enumerate(self.rows):
            if all(row.get(key) == value for key, value in predicate.items()):
                self.rows[index] = deepcopy(replacement)
                return SimpleNamespace(matched_count=1)
        return SimpleNamespace(matched_count=0)


def _registry():
    current, events = _Collection(), _Collection()
    OnboardingPreparationRegistry.ensure_indexes(current, events)
    return OnboardingPreparationRegistry(current, events), current, events, object()


def _draft(**updates):
    return {
        "tenant_id": "tenant-customer-A", "offer_id": "OFF-SYNTHETIC",
        "candidate_id": "CND-SYNTHETIC", "source_offer_revision": 3,
        "source_offer_fingerprint": "a" * 128,
        "actor_principal_id": "HR-DIRECTOR-A",
        "idempotency_key": "onboarding-create-A", **updates,
    }


def test_preparation_never_misrepresents_employment_admission():
    """Even fully confirmed operational tasks cannot unblock protected gates."""
    registry, current, events, tx = _registry()
    original = registry.create(**_draft(), session=tx)
    assert original["status"] == "PREPARATION_ONLY"
    assert original["admission_ready"] is False
    assert original["tasks"] == {key: "PENDING" for key in PREPARATION_TASKS}
    assert original["admission_gates"] == {key: "BLOCKED" for key in ADMISSION_GATES}
    assert registry.create(**_draft(), session=tx)["plan_id"] == original["plan_id"]
    revision = 1
    for task in PREPARATION_TASKS:
        updated = registry.confirm_task(
            tenant_id="tenant-customer-A", offer_id="OFF-SYNTHETIC",
            task_code=task, expected_revision=revision,
            reason="Synthetic operational readiness attestation",
            actor_principal_id="HR-DIRECTOR-A",
            idempotency_key="confirm-" + task, session=tx,
        )
        revision += 1
        assert updated["revision"] == revision
        assert updated["tasks"][task] == "CONFIRMED"
        assert updated["admission_ready"] is False
        assert all(status == "BLOCKED" for status in updated["admission_gates"].values())
    assert len(current.rows) == 1
    assert len(events.rows) == 1 + len(PREPARATION_TASKS)
    assert "Synthetic operational readiness attestation" not in repr(events.rows)
    assert "SIGNED_OFFER_ACCEPTANCE" in original["admission_gates"]


def test_divergent_replay_stale_revision_and_protected_task_reject():
    """Reject changed source identity, stale task or blocked admission flag."""
    registry, current, events, tx = _registry()
    registry.create(**_draft(), session=tx)
    with pytest.raises(OnboardingPreparationConflict):
        registry.create(**_draft(candidate_id="CND-OTHER"), session=tx)
    with pytest.raises(OnboardingPreparationError) as error:
        registry.confirm_task(
            tenant_id="tenant-customer-A", offer_id="OFF-SYNTHETIC",
            task_code="EMPLOYEE_ADMISSION_AUTHORITY", expected_revision=1,
            reason="Must fail", actor_principal_id="HR-DIRECTOR-A",
            idempotency_key="blocked-command", session=tx,
        )
    assert error.value.code == "ONBOARDING_TASK_NOT_CONFIRMABLE"
    first = registry.confirm_task(
        tenant_id="tenant-customer-A", offer_id="OFF-SYNTHETIC",
        task_code="EQUIPMENT_READINESS", expected_revision=1,
        reason="Equipment prepared", actor_principal_id="HR-DIRECTOR-A",
        idempotency_key="task-1", session=tx,
    )
    assert first["revision"] == 2
    with pytest.raises(OnboardingPreparationConflict):
        registry.confirm_task(
            tenant_id="tenant-customer-A", offer_id="OFF-SYNTHETIC",
            task_code="ORIENTATION_SCHEDULED", expected_revision=1,
            reason="Stale revision", actor_principal_id="HR-DIRECTOR-A",
            idempotency_key="task-stale", session=tx,
        )
    assert len(events.rows) == 2


def test_exact_tenant_read_and_source_fingerprint_fail_closed():
    """No cross-tenant read and no silent acceptance of mutated records."""
    registry, current, events, tx = _registry()
    registry.create(**_draft(), session=tx)
    with pytest.raises(OnboardingPreparationNotFound):
        registry.get(tenant_id="tenant-other", offer_id="OFF-SYNTHETIC", session=tx)
    current.rows[0]["tasks"]["EQUIPMENT_READINESS"] = "CONFIRMED"
    with pytest.raises(OnboardingPreparationError) as error:
        registry.get(tenant_id="tenant-customer-A", offer_id="OFF-SYNTHETIC", session=tx)
    assert error.value.code == "ONBOARDING_RECORD_FINGERPRINT_MISMATCH"
    assert events.rows[0]["action"] == "ONBOARDING_PREPARATION_CREATED"


# ARTIFACT: tests/unit/test_onboarding_preparation_registry.py
# VERSION: v1.0.0-HR11-NONADMISSION-CERT
# AUTHORITY BOUNDARY: Registry unit tests only; real IAM remains in source.
# TENANT POSTURE: Isolated exact-tenant records.
# FAIL-CLOSED POSTURE: Stale tasks, admission claims and divergent keys reject.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
