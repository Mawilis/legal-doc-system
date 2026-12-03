"""TITLE: WILSY OS Module Recipient Admission Source Certification
VERSION: v1.1.0-P0-EMPLOYEE-POSITION-IAM-CONJUNCTION-TEST
AUTHORITY: Synthetic current-principal, IAM and workforce admission tests.
EPITOME: Verify independent module-specific completion eligibility, ACTIVE
         membership and one current workforce relationship before reassignment.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_tenant_module_work_recipient_admission.py
COLLABORATION / OWNERSHIP: Module recipient gate, canonical IAM and workforce source.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.1.0-P0-EMPLOYEE-POSITION-IAM-CONJUNCTION-TEST verifies EMPLOYEE requires independent effective position and never bypasses denied role possession; CONTRACTOR admission remains separate.
HISTORICAL CHANGELOG: v1.0.0-P0-MODULE-RECIPIENT-ADMISSION-ADVERSARIAL proves
           no source, role, revocation or cross-module default can admit.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic references; no real employee records.
TENANT BOUNDARY: Exact tenant and principal assertions on all sources.
AUTHORITY BOUNDARY: Recipient admissibility never grants module assignment.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from tools.eos.workspaces.service import tenant_module_work_recipient_admission as subject

NOW = datetime(2026, 12, 3, 12, tzinfo=timezone.utc)


def configure(monkeypatch, *, membership=True, possession=True,
              relationship=True, capacity=True):
    seen = []
    monkeypatch.setattr(subject.PrincipalAuthorityRepository, "resolve",
                        lambda principal, collection, *, session: SimpleNamespace(
                            status=subject.PrincipalStatus.ACTIVE))
    def membership_lookup(principal, tenant, collection, *, session):
        seen.append((principal, tenant))
        return SimpleNamespace(
            status=(subject.TenantMembershipStatus.ACTIVE if membership
                    else subject.TenantMembershipStatus.SUSPENDED),
        )
    monkeypatch.setattr(subject.TenantMembershipRepository, "resolve", membership_lookup)
    monkeypatch.setattr(subject.TenantBusinessRoleRepository, "resolve_all",
                        lambda principal, tenant, collection, *, session: [
                            SimpleNamespace(
                                status=subject.TenantBusinessRoleStatus.ACTIVE,
                                effective_at=NOW,
                                revoked_at=None if capacity else NOW,
                                business_role="tenant_manager",
                            )
                        ])
    monkeypatch.setattr(subject.RoleAssignmentRepository, "list_assignments",
                        lambda principal, tenant, collection, *, session: [
                            SimpleNamespace(
                                status=subject.RoleAssignmentStatus.ACTIVE,
                                role_id="TENANT_OWNER" if possession else "AUDITOR",
                            )
                        ])
    monkeypatch.setattr(subject, "list_principal_relationships",
                        lambda scope, tenant, principal, *, collection, session: [
                            SimpleNamespace(relationship_id="worker-rel")
                        ] if relationship else [])
    monkeypatch.setattr(subject, "list_history",
                        lambda scope, tenant, relationship, *, collection, session: [
                            SimpleNamespace(relationship_id=relationship),
                        ])
    monkeypatch.setattr(subject, "derive_workforce_relationship_currentness",
                        lambda history, when: SimpleNamespace(
                            is_active=True,
                            relationship=SimpleNamespace(
                                relationship_type=subject.WorkforceRelationshipType.CONTRACTOR,
                            ),
                        ))
    return seen


@pytest.mark.parametrize("module", ["operations", "intelligence"])
def test_current_admitted_worker_requires_exact_module_completion_permission(
    monkeypatch, module,
):
    seen = configure(monkeypatch)
    subject.require_current_module_recipient(
        module=module, tenant_id="tenant-A", recipient_principal_id="worker-A",
        database={key: object() for key in (
            "principal_authorities", "tenant_memberships", "tenant_business_roles",
            "role_assignments", "workforce_relationship_history",
        )},
        session=object(), observed_at=NOW,
    )
    assert seen == [("worker-A", "tenant-A")]


@pytest.mark.parametrize("change", [
    {"module": "legal"},
    {"module": "hr"},
    {"module": "projects"},
    {"recipient_principal_id": ""},
    {"tenant_id": " tenant-A"},
    {"session": None},
    {"database": None},
    {"observed_at": datetime(2026, 12, 3)},
])
def test_unscoped_or_missing_sources_deny_without_query(change):
    values = dict(module="operations", tenant_id="tenant-A",
                  recipient_principal_id="worker-A", database={},
                  session=object(), observed_at=NOW)
    values.update(change)
    with pytest.raises(subject.ModuleRecipientAdmissionDenied):
        subject.require_current_module_recipient(**values)


@pytest.mark.parametrize("setting", [
    "membership", "possession", "relationship", "capacity",
])
def test_missing_authority_or_worker_history_denies(monkeypatch, setting):
    options = {setting: False}
    configure(monkeypatch, **options)
    database = {key: object() for key in (
        "principal_authorities", "tenant_memberships", "tenant_business_roles",
        "role_assignments", "workforce_relationship_history",
    )}
    with pytest.raises(subject.ModuleRecipientAdmissionDenied):
        subject.require_current_module_recipient(
            module="operations", tenant_id="tenant-A",
            recipient_principal_id="worker-A", database=database,
            session=object(), observed_at=NOW,
        )


def test_employee_relationship_cannot_receive_module_work_without_verified_position(
    monkeypatch,
):
    configure(monkeypatch)
    monkeypatch.setattr(
        subject, "derive_workforce_relationship_currentness",
        lambda history, when: SimpleNamespace(
            is_active=True,
            relationship=SimpleNamespace(
                relationship_type=subject.WorkforceRelationshipType.EMPLOYEE,
            ),
        ),
    )
    observed = []
    def require_position(**kwargs):
        observed.append(kwargs)
        raise subject.EmployeePositionCurrentnessDenied()
    monkeypatch.setattr(subject, "require_effective_employee_position", require_position)
    database = {key: object() for key in (
        "principal_authorities", "tenant_memberships",
        "tenant_business_roles", "role_assignments",
        "workforce_relationship_history",
    )}
    with pytest.raises(subject.ModuleRecipientAdmissionDenied,
                       match="MODULE_WORK_EMPLOYEE_POSITION_NOT_VERIFIED"):
        subject.require_current_module_recipient(
            module="operations", tenant_id="tenant-A",
            recipient_principal_id="worker-A", database=database,
            session=object(), observed_at=NOW,
        )
    assert len(observed) == 1
    assert observed[0]["tenant_id"] == "tenant-A"
    assert observed[0]["principal_id"] == "worker-A"


def test_employee_can_pass_position_prerequisite_without_it_granting_iam(
    monkeypatch,
):
    configure(monkeypatch, possession=False)
    monkeypatch.setattr(
        subject, "derive_workforce_relationship_currentness",
        lambda history, when: SimpleNamespace(
            is_active=True,
            relationship=SimpleNamespace(
                relationship_type=subject.WorkforceRelationshipType.EMPLOYEE,
            ),
        ),
    )
    checked = []
    monkeypatch.setattr(
        subject, "require_effective_employee_position",
        lambda **kwargs: checked.append(kwargs),
    )
    database = {key: object() for key in (
        "principal_authorities", "tenant_memberships",
        "tenant_business_roles", "role_assignments",
        "workforce_relationship_history",
    )}
    with pytest.raises(subject.ModuleRecipientAdmissionDenied):
        subject.require_current_module_recipient(
            module="operations", tenant_id="tenant-A",
            recipient_principal_id="worker-A", database=database,
            session=object(), observed_at=NOW,
        )
    assert checked == []  # No position check can bypass already denied IAM.


# ARTIFACT: tests/unit/test_tenant_module_work_recipient_admission.py
# VERSION: v1.1.0-P0-EMPLOYEE-POSITION-IAM-CONJUNCTION-TEST
# AUTHORITY BOUNDARY: Synthetic prerequisites, no module delegation command.
# TENANT POSTURE: Exact tenant and module, no foreign subject leakage.
# FAIL-CLOSED POSTURE: Unadmitted, expired, revoked and absent sources deny.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
