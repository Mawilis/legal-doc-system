"""TITLE: Employer employee-admission authorization boundary tests.
VERSION: v1.0.0-EMPLOYEE-ADMISSION-TEST
AUTHORITY: Synthetic authorization denial test only.
EPITOME: Ensure no admission source is touched when current employer IAM denies.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_employee_admission_command.py
CERTIFICATION / UPDATE DATE: 2026-12-10.
COLLABORATION / OWNERSHIP: HR admission command and tenant authorization owners.
CHANGELOG: Covers the fail-closed employer admission permission boundary.
COMPLIANCE: POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic identifiers only.
TENANT BOUNDARY: Exact tenant-scoped command.
AUTHORITY BOUNDARY: No employee, role, headcount or capacity mutation.
FINANCIAL EXECUTION AUTHORITY: None.
"""
from unittest.mock import Mock
import pytest

from tools.eos.saas.hr import employee_admission_command as subject
from tools.eos.auth.tenant_authorization import TenantAuthorizationDecision, TenantAuthorizationReason

class Session:
    in_transaction=True

class Database:
    def __getitem__(self,key):
        collection=Mock()
        collection.find_one.return_value=None
        return collection

def test_employee_admission_denies_before_any_employee_or_headcount_mutation(monkeypatch):
    decision=TenantAuthorizationDecision(False,TenantAuthorizationReason.PERMISSION_NOT_GRANTED)
    monkeypatch.setattr(subject,"authorize_tenant_operation",lambda **kwargs: decision)
    db=Database()
    with pytest.raises(subject.EmployeeAdmissionError,match="EMPLOYER_AUTHORIZATION_DENIED"):
        subject.admit_employee(
            database=db,session=Session(),tenant_id="tenant-A",candidate_id="candidate-A",
            principal_id="principal-A",employee_id="employee-A",offer_id="offer-A",
            requisition_id="req-A",actor_principal_id="admission-officer",
            idempotency_key="admission-key-0001",hiring_registry=object(),
            headcount_registry=object(),candidate_capacity=object(),
            employee_profile_source=object(),principal_repository=object(),
            membership_repository=object(),role_assignment_repository=object(),
            business_role_repository=object(),
        )

def test_employee_admission_rejects_self_admission_before_source_mutation(monkeypatch):
    monkeypatch.setattr(subject,"authorize_tenant_operation",lambda **kwargs:
        TenantAuthorizationDecision(True,TenantAuthorizationReason.AUTHORIZED,
            "tenant_hr_director","PLATFORM_EMPLOYEE_ADMISSION_OFFICER"))
    db=Database()
    with pytest.raises(subject.EmployeeAdmissionError,match="SELF_ADMISSION_DENIED"):
        subject.admit_employee(
            database=db,session=Session(),tenant_id="tenant-A",candidate_id="candidate-A",
            principal_id="principal-A",employee_id="employee-A",offer_id="offer-A",
            requisition_id="req-A",actor_principal_id="principal-A",
            idempotency_key="admission-key-0002",hiring_registry=object(),
            headcount_registry=object(),candidate_capacity=object(),
            employee_profile_source=object(),principal_repository=object(),
            membership_repository=object(),role_assignment_repository=object(),
            business_role_repository=object(),
        )

# ARTIFACT: tests/unit/test_employee_admission_command.py
# VERSION: v1.0.0-EMPLOYEE-ADMISSION-TEST
# AUTHORITY BOUNDARY: Synthetic unit tests only.
# FAIL-CLOSED POSTURE: Employer IAM denial blocks every admission mutation.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
