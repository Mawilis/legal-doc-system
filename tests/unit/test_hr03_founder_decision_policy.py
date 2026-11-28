"""TITLE: WILSY OS Canonical Owner approval and rejection authority deny matrix
VERSION: v1.0.0-HR03-FOUNDER-DECISION-CERT
AUTHORITY: WILSY OS Core Governance — regression certification only.
EPITOME: Canonical Owner approval and rejection authority deny matrix without creating production IAM, tenant or state.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr03_founder_decision_policy.py
COLLABORATION / OWNERSHIP: Python EOS HR03 approval graph and its source consumers.
CERTIFICATION / UPDATE DATE: 2026-11-28
CHANGELOG: v1.0.0-HR03-FOUNDER-DECISION-CERT establishes source-owned, fail-closed approval certification.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic principals, database doubles and no secrets.
TENANT BOUNDARY: Explicit canonical and hostile tenant fixtures.
AUTHORITY BOUNDARY: Tests never create an authenticated business grant.
FINANCIAL AUTHORITY BOUNDARY: No execution, payroll or settlement authority.
FAIL-CLOSED POSTURE: Divergent, denied and stale decisions are asserted as errors.
"""
from __future__ import annotations

from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from tools.eos.auth.tenant_authority_policy import (
    ELIGIBLE,
    DENY,
    tenant_role_operation_eligibility,
)
from tools.eos.api.hr_organization_founder_decision_policy import (
    FOUNDER_DECISION_BASIS,
    INDEPENDENT_DECISION_BASIS,
    organization_decision_basis,
)

CANONICAL_TENANT = "WILSYTENANT-4CD2FZ4O"
REASON = "As founding Owner, I explicitly approve this internal organization classification."


def authority(*, tenant=CANONICAL_TENANT, role="tenant_owner", admitted=True):
    return SimpleNamespace(
        tenant_id=tenant,
        decision=SimpleNamespace(business_role=role, authorized=admitted),
    )


def decide(auth, *, actor="founder", maker="founder", submitted_by="founder",
           decision="APPROVE", reason=REASON, acknowledge=True):
    return organization_decision_basis(
        authorization=auth, actor=actor, created_by=maker,
        submitted_by=submitted_by, decision=decision, reason=reason,
        founder_override_acknowledged=acknowledge,
    )


def test_canonical_owner_explicit_compensating_approval():
    assert decide(authority()) == FOUNDER_DECISION_BASIS


@pytest.mark.parametrize("tenant,role,admitted,ack,decision,reason", [
    ("OTHER-TENANT", "tenant_owner", True, True, "APPROVE", REASON),
    (CANONICAL_TENANT, "tenant_hr_director", True, True, "APPROVE", REASON),
    (CANONICAL_TENANT, "tenant_hr_manager", True, True, "APPROVE", REASON),
    (CANONICAL_TENANT, "tenant_owner", False, True, "APPROVE", REASON),
    (CANONICAL_TENANT, "tenant_owner", True, False, "APPROVE", REASON),
    (CANONICAL_TENANT, "tenant_owner", True, True, "APPROVE", "Too short"),
])
def test_never_default_to_self_approval(tenant, role, admitted, ack, decision, reason):
    with pytest.raises(HTTPException) as error:
        decide(
            authority(tenant=tenant, role=role, admitted=admitted),
            acknowledge=ack, decision=decision, reason=reason,
        )
    assert error.value.status_code == 403
    assert error.value.detail == "ORGANIZATION_MAKER_CANNOT_APPROVE"


def test_canonical_owner_explicitly_justified_self_rejection():
    assert decide(authority(), decision="REJECT") == FOUNDER_DECISION_BASIS


def test_independent_authorized_checker_retains_existing_path():
    assert decide(
        authority(role="tenant_hr_director"), actor="checker",
        acknowledge=False,
    ) == INDEPENDENT_DECISION_BASIS


def test_independent_checker_cannot_masquerade_as_founder_exception():
    with pytest.raises(HTTPException) as error:
        decide(authority(), actor="checker", acknowledge=True)
    assert error.value.status_code == 422


def test_self_approval_requires_owner_on_selected_capacity_not_just_owner_otherwise():
    assert decide(authority(role="tenant_owner")) == FOUNDER_DECISION_BASIS
    with pytest.raises(HTTPException):
        decide(authority(role="tenant_hr_director"))


def test_founder_capacity_is_eligible_only_for_explicit_employer_org_operations():
    assert tenant_role_operation_eligibility(
        "tenant_owner", "platform_employer_organization_read"
    ) == ELIGIBLE
    assert tenant_role_operation_eligibility(
        "tenant_owner", "platform_employer_organization_decide"
    ) == ELIGIBLE
    assert tenant_role_operation_eligibility(
        "tenant_owner", "platform_employer_organization_create"
    ) == DENY
    assert tenant_role_operation_eligibility(
        "tenant_hr_manager", "platform_employer_organization_decide"
    ) == DENY
    # Eligibility is not possession of permission or an authenticated grant.

# ARTIFACT: tests/unit/test_hr03_founder_decision_policy.py
# VERSION: v1.0.0-HR03-FOUNDER-DECISION-CERT
# AUTHORITY BOUNDARY: Regression evidence, no permissions or business grants.
# TENANT POSTURE: Exact authenticated source scope; hostile scope denied.
# FAIL-CLOSED POSTURE: No synthetic approval success on malformed evidence.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
