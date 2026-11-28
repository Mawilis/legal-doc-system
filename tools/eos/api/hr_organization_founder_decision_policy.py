"""TITLE: WILSY OS canonical Owner compensating approval decision
VERSION: v1.1.0-HR03-EXPLICIT-OWNER-APPROVE-REJECT
AUTHORITY: Independently admitted EOS Organization decision IAM.
EPITOME: Explicitly acknowledged, audit-recorded Owner approval or rejection
         of nonfinancial canonical company organization proposals.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/hr_organization_founder_decision_policy.py
COLLABORATION / OWNERSHIP: HR Organization source commands and tenant IAM.
CERTIFICATION / UPDATE DATE: 2026-11-28
CHANGELOG: v1.1.0-HR03-EXPLICIT-OWNER-APPROVE-REJECT supports both justified Owner decisions without
           weakening the independent checker boundary for other capacities.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Authorization comes from current principal, not
          browser headers; no privileges or secrets are minted.
TENANT BOUNDARY: Exact WILSY company tenant only for Founder exception.
AUTHORITY BOUNDARY: Separate tenant_owner capacity and organization:decide
          must already be independently admitted.
FINANCIAL AUTHORITY BOUNDARY: No payroll, employment, financial execution.
FAIL-CLOSED POSTURE: Missing acknowledgement, reason or role is denied.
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
# VERSION: v1.1.0-HR03-EXPLICIT-OWNER-APPROVE-REJECT
# AUTHORITY BOUNDARY: Separately granted current decision IAM required.
# TENANT POSTURE: Only canonical company Owner may acknowledge a self-decision.
# FAIL-CLOSED POSTURE: Other principal, capacity and tenant decisions denied.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
