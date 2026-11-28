"""WILSY OS — canonical-company founding Owner organization decision policy.

VERSION: v1.1.0-HR03-EXPLICIT-OWNER-APPROVE-REJECT
AUTHORITY: Separately admitted EOS organization:decide IAM, current selected
          tenant_owner capacity, exact canonical WILSY company tenant.
EPITOME: Explicit, audited owner-maker decision for internal nonfinancial
         HR organization proposals where the canonical employer lacks a
         second qualified checker. No default for other tenants or HR roles.
SECURITY: Preserve maker/checker separation elsewhere; never infer Owner
          from tenant headers or client input; no permissions issued.
FINANCIAL: No employment admission, payroll, settlement or financial action.
"""
from __future__ import annotations

from typing import Any

from fastapi import HTTPException

from tools.eos.auth.workspace_bootstrap_projection import WILSY_COMPANY_TENANT_ID

FOUNDER_DECISION_BASIS = "WILSY_CANONICAL_OWNER_COMPENSATING_REVIEW_V1"
INDEPENDENT_DECISION_BASIS = "INDEPENDENT_ORGANIZATION_CHECKER_V1"


def organization_decision_basis(
    *,
    authorization: Any,
    actor: str,
    created_by: str,
    submitted_by: str | None,
    decision: str,
    reason: str,
    founder_override_acknowledged: bool,
) -> str:
    """Require separately authorized owner and explicit accountability for either documented Owner decision.

    Caller must apply this inside its transaction using its current source
    record. The EOS RequireTenantAuthorization dependency must admit the exact
    organization decision permission BEFORE this helper can run.
    """
    maker = actor in (created_by, submitted_by)
    if not maker:
        if founder_override_acknowledged:
            raise HTTPException(422, "ORGANIZATION_FOUNDER_ACK_NOT_APPLICABLE")
        return INDEPENDENT_DECISION_BASIS

    decision_authority = getattr(authorization, "decision", None)
    if not (
        authorization.tenant_id == WILSY_COMPANY_TENANT_ID
        and getattr(decision_authority, "authorized", False) is True
        and getattr(decision_authority, "business_role", None) == "tenant_owner"
        and decision in ("APPROVE", "REJECT")
        and founder_override_acknowledged is True
        and isinstance(reason, str)
        and len(reason.strip()) >= 20
    ):
        raise HTTPException(403, "ORGANIZATION_MAKER_CANNOT_APPROVE")

    return FOUNDER_DECISION_BASIS


# ARTIFACT: tools/eos/api/hr_organization_founder_decision_policy.py
# AUTHORITY BOUNDARY: No IAM grants. Current explicit tenant_owner capacity and
# exact canonical-WILSY organization decision IAM remain independently required.
