"""TITLE: Staged employee identity binding unit tests.
VERSION: v1.0.0-STAGED-EMPLOYEE-BINDING-TEST
AUTHORITY: Synthetic persistence and identity authorities only.
EPITOME: Verify pre-employee staging denies without active candidate IAM and maker/checker separation.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_staged_employee_identity_binding.py
CERTIFICATION / UPDATE DATE: 2026-12-10.
COLLABORATION / OWNERSHIP: Employee identity binding and admission command owners.
CHANGELOG: Covers non-active staging boundary and independent checker requirement.
COMPLIANCE: POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic identifiers only; no raw identity evidence.
TENANT BOUNDARY: Exact tenant/candidate/employee/principal.
AUTHORITY BOUNDARY: No employee record or IAM is created by staging.
FINANCIAL EXECUTION AUTHORITY: None.
"""
from unittest.mock import Mock
import pytest

from tools.eos.saas.hr import staged_employee_identity_binding as subject

class Session:
    in_transaction=True

class Database:
    def __getitem__(self,key):
        collection=Mock()
        collection.find_one.return_value=None
        return collection

def test_staging_requires_current_candidate_enrollment_before_any_binding_write():
    current,events=Mock(),Mock()
    with pytest.raises(subject.StagedEmployeeBindingError,match="CANDIDATE_ENROLLMENT_NOT_CURRENT"):
        subject.stage_employee_identity_binding(
            current=current,events=events,database=Database(),
            tenant_id="tenant-A",candidate_id="candidate-A",employee_id="employee-A",
            principal_id="principal-A",evidence_reference="evidence-ref-0001",
            maker_principal_id="maker-A",session=Session(),
        )
    current.insert_one.assert_not_called()
    events.insert_one.assert_not_called()

def test_identity_checker_cannot_verify_own_staged_binding():
    current,events,database=Mock(),Mock(),Database()
    current.find_one.return_value={
        "_id":"stage-1","tenant_id":"tenant-A","candidate_id":"candidate-A",
        "employee_id":"employee-A","principal_id":"principal-A",
        "evidence_reference":"evidence-ref-0001","status":"SUBMITTED",
        "revision":1,"maker_principal_id":"maker-A",
    }
    with pytest.raises(subject.StagedEmployeeBindingError,match="INDEPENDENCE_REQUIRED"):
        subject.verify_staged_employee_identity_binding(
            current=current,events=events,database=database,
            tenant_id="tenant-A",employee_id="employee-A",
            checker_principal_id="maker-A",session=Session(),
        )
    current.find_one_and_update.assert_not_called()

# ARTIFACT: tests/unit/test_staged_employee_identity_binding.py
# VERSION: v1.0.0-STAGED-EMPLOYEE-BINDING-TEST
# AUTHORITY BOUNDARY: Synthetic unit tests only.
# FAIL-CLOSED POSTURE: Missing current enrollment or independent checker denies.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
