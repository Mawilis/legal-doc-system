"""TITLE: WILSY EOS candidate capacity and employee admission boundary tests.
VERSION: v1.0.0-HR-CAPACITY-ADMISSION-BOUNDARIES
AUTHORITY: Synthetic unit tests for fail-closed boundaries only.
EPITOME: Exercise transaction, KMS and missing-authority denial without production claims.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr_candidate_employee_admission_boundaries.py
COLLABORATION / OWNERSHIP: WILSY EOS HR lifecycle, IAM and security owners.
CERTIFICATION / UPDATE DATE: 2026-12-10.
CHANGELOG: Adds import/runtime smoke tests for new capacity, KMS outbox, staged identity and admission commands.
COMPLIANCE: Test fixture contains no real identity or production provider data.
SECURITY / PRIVACY POSTURE: Synthetic identifiers only.
TENANT BOUNDARY: Exact tenant checks are separately exercised by integration suites.
AUTHORITY BOUNDARY: No external issuer, KMS, SES or employer evidence is simulated as production.
FINANCIAL EXECUTION AUTHORITY: None.
"""
from __future__ import annotations
from datetime import datetime,timezone
from types import SimpleNamespace
import pytest

from tools.eos.saas.hr.candidate_capacity_registry import CandidateCapacityRegistry,CandidateCapacityError
from tools.eos.saas.hr.candidate_activation_delivery_outbox import CandidateActivationDeliveryOutbox,CandidateActivationOutboxError
from tools.eos.saas.hr.staged_employee_identity_binding import stage_employee_identity_binding,StagedEmployeeBindingError
from tools.eos.saas.hr.employer_employee_admission import admit_employee,EmployeeAdmissionError

class NoTransaction:
    in_transaction=False

class ActiveTransaction:
    in_transaction=True

def test_capacity_registry_requires_caller_transaction():
    registry=CandidateCapacityRegistry(object(),object(),object())
    with pytest.raises(CandidateCapacityError,match="TRANSACTION_REQUIRED"):
        registry.propose_limit(tenant_id="tenant-A",actor_id="maker-A",
            max_active_candidates=5,reason="approved candidate intake capacity",
            expected_revision=None,session=NoTransaction())

def test_activation_outbox_fails_closed_without_real_kms_key_configuration(monkeypatch):
    monkeypatch.delenv("WILSY_HR_ACTIVATION_KMS_KEY_ID",raising=False)
    monkeypatch.delenv("WILSY_HR_ACTIVATION_KMS_REGION",raising=False)
    monkeypatch.delenv("AWS_REGION",raising=False)
    monkeypatch.delenv("AWS_DEFAULT_REGION",raising=False)
    with pytest.raises(CandidateActivationOutboxError,match="KMS_KEY_ARN_REQUIRED"):
        CandidateActivationDeliveryOutbox(object(),object(),kms_client=object())

def test_staged_identity_binding_requires_caller_transaction():
    with pytest.raises(StagedEmployeeBindingError,match="TRANSACTION_REQUIRED"):
        stage_employee_identity_binding(current=object(),events=object(),database=object(),
            tenant_id="tenant-A",candidate_id="candidate-A",employee_id="employee-A",
            principal_id="principal-A",evidence_reference="issuer-proof-0001",
            maker_principal_id="maker-A",session=NoTransaction(),now=datetime.now(timezone.utc))

def test_employee_admission_requires_caller_transaction_before_source_access():
    with pytest.raises(EmployeeAdmissionError,match="TRANSACTION_REQUIRED"):
        admit_employee(database=object(),hiring_registry=object(),headcount_registry=object(),
            capacity_authority=object(),tenant_id="tenant-A",offer_id="offer-A",
            employee_record={},employer_principal_id="admission-officer-A",
            session=NoTransaction())


def test_tenant_employee_is_a_non_authorizing_canonical_business_role():
    from tools.eos.auth.tenant_business_role import TenantBusinessRoleAuthority,TenantBusinessRoleStatus
    from tools.eos.auth.tenant_authority_policy import TENANT_ROLES,tenant_role_operation_eligibility,DENY
    now=datetime.now(timezone.utc)
    fact=TenantBusinessRoleAuthority(principal_id="principal-A",tenant_id="tenant-A",
        business_role="tenant_employee",status=TenantBusinessRoleStatus.ACTIVE,
        revision=0,effective_at=now,revoked_at=None)
    assert fact.business_role in TENANT_ROLES
    assert tenant_role_operation_eligibility(fact.business_role,"hr_employee_relation_write") is DENY
