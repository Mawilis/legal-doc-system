"""TITLE: WILSY EOS HR18 independently authorized offer bulk preflight HTTP router.
VERSION: v1.0.0-TENANT-IAM-SEGREGATED-BULK-PREFLIGHT
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Admit exact-tenant candidate offer bulk source preflight only through the existing independent EOS Submit, Decide and Send permissions, without any batch mutation.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/offer_bulk_preflight_router.py
COLLABORATION / OWNERSHIP: Mounted by hiring_lifecycle_router, RequireTenantAuthorization, HiringLifecycleRegistry, offer_bulk_preflight and exact snapshot transaction.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.0.0-TENANT-IAM-SEGREGATED-BULK-PREFLIGHT mounts separated IAM-protected read-only preflight endpoints and returns deterministic evidence but NEVER execution authorization.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: No candidate PII or body-supplied tenant/actor/action; all returned identifiers were explicitly requested by an authorized principal.
TENANT BOUNDARY: EOS authenticated context is exclusive tenant source; canonical Mongo reads are exact tenant and caller session.
AUTHORITY BOUNDARY: Submit, decide, queue dispatch use separate tenant+employer capabilities; preview does not grant approval, send or bulk command rights.
FINANCIAL AUTHORITY BOUNDARY: No money execution, payroll, payment or employee admission.
"""

from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.api.tenant_authorization_http import (
    RequireTenantAuthorization, TenantAuthorizationContext,
)
from tools.eos.kernel.db import get_client, get_database
from tools.eos.saas.hr.hiring_lifecycle_registry import (
    CANDIDATE_COLLECTION, OFFER_COLLECTION, EVENT_COLLECTION,
    HiringLifecycleRegistry,
)
from tools.eos.saas.hr.offer_bulk_preflight import (
    OfferBulkExpectedRevision, OfferBulkPreflightError, preflight_offer_batch,
)

router = APIRouter(prefix="/offers/bulk", tags=["Governed Offer Batch Preflight"])

_SUBMIT = RequireTenantAuthorization(
    "hr:hiring_offer:submit", "hr_hiring_offer_submit",
    platform_employer_permission_id="platform_employer:hiring_offer:submit",
    platform_employer_operation="platform_employer_hiring_offer_submit",
)
_DECIDE = RequireTenantAuthorization(
    "hr:hiring_offer:decide", "hr_hiring_offer_decide",
    platform_employer_permission_id="platform_employer:hiring_offer:decide",
    platform_employer_operation="platform_employer_hiring_offer_decide",
)
_DISPATCH = RequireTenantAuthorization(
    "hr:hiring_offer:send", "hr_hiring_offer_send",
    platform_employer_permission_id="platform_employer:hiring_offer:send",
    platform_employer_operation="platform_employer_hiring_offer_send",
)


class BulkPreflightItem(BaseModel):
    """Source reference and revision; no authority, tenant or candidate PII."""

    model_config = ConfigDict(extra="forbid")
    offer_id: str = Field(min_length=1, max_length=180, pattern=r"^[A-Za-z0-9][A-Za-z0-9._:-]*$")
    expected_revision: int = Field(strict=True, ge=1)


class BulkPreflightRequest(BaseModel):
    """Bounded, strict request with neither caller-supplied tenant nor action."""

    model_config = ConfigDict(extra="forbid")
    offers: list[BulkPreflightItem] = Field(min_length=1, max_length=25)


def _plan(
    *, body: BulkPreflightRequest,
    action: str, context: TenantAuthorizationContext,
) -> dict[str, object]:
    """Return read-only proof from one snapshot transaction; no mutation path."""
    db, client = get_database(), get_client()
    if db is None or client is None:
        raise HTTPException(status_code=503, detail="HR18_BULK_DATABASE_UNAVAILABLE")
    try:
        with client.start_session() as session:
            result = session.with_transaction(
                lambda tx: preflight_offer_batch(
                    registry=HiringLifecycleRegistry(
                        db[CANDIDATE_COLLECTION], db[OFFER_COLLECTION], db[EVENT_COLLECTION],
                    ),
                    tenant_id=context.tenant_id,
                    actor_principal_id=context.identity.identity_id,
                    requested_action=action,
                    expected_offers=tuple(
                        OfferBulkExpectedRevision(row.offer_id, row.expected_revision)
                        for row in body.offers
                    ),
                    now=datetime.now(timezone.utc), session=tx,
                ),
                read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority", j=True),
                read_preference=ReadPreference.PRIMARY,
            )
    except OfferBulkPreflightError as exc:
        if exc.code in {"HR18_BULK_OFFER_NOT_ADMITTED", "HR18_BULK_MAKER_CHECKER_DENIED"}:
            raise HTTPException(status_code=403, detail="HR18_BULK_NOT_ADMITTED") from exc
        if exc.code in {
            "HR18_BULK_REVISION_OR_SOURCE_STALE", "HR18_BULK_STATE_NOT_ADMITTED",
            "HR18_BULK_OFFER_EXPIRED", "HR18_BULK_APPROVAL_EVIDENCE_REQUIRED",
        }:
            raise HTTPException(status_code=409, detail="HR18_BULK_SOURCE_CONFLICT") from exc
        raise HTTPException(status_code=422, detail="HR18_BULK_REQUEST_INVALID") from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="HR18_BULK_PREFLIGHT_UNAVAILABLE") from exc
    return {
        "operation": result.requested_action,
        "offer_count": result.offer_count,
        "offer_ids": list(result.ordered_offer_ids),
        "expected_revisions": list(result.expected_revisions),
        "snapshot_sha3_512": result.snapshot_sha3_512,
        "checked_at": result.checked_at.isoformat(),
        "execution_authorized": False,
        "mutations_committed": 0,
        "employer_signed": False,
        "candidate_accepted": False,
        "employee_admitted": False,
    }


@router.post("/submit/preflight")
def preview_bulk_offer_submission(
    body: BulkPreflightRequest,
    context: TenantAuthorizationContext = Depends(_SUBMIT),
) -> dict[str, object]:
    """Inspect DRAFT offer references only under separately admitted Submit IAM."""
    return _plan(body=body, action="SUBMIT", context=context)


@router.post("/decision/preflight")
def preview_bulk_offer_decision(
    body: BulkPreflightRequest,
    context: TenantAuthorizationContext = Depends(_DECIDE),
) -> dict[str, object]:
    """Inspect SUBMITTED offers only under independently admitted checker IAM."""
    return _plan(body=body, action="DECIDE", context=context)


@router.post("/dispatch/preflight")
def preview_bulk_offer_dispatch(
    body: BulkPreflightRequest,
    context: TenantAuthorizationContext = Depends(_DISPATCH),
) -> dict[str, object]:
    """Inspect independently APPROVED offers only under admitted Send IAM."""
    return _plan(body=body, action="QUEUE_DISPATCH", context=context)


# ARTIFACT: tools/eos/api/offer_bulk_preflight_router.py
# VERSION: v1.0.0-TENANT-IAM-SEGREGATED-BULK-PREFLIGHT
# AUTHORITY BOUNDARY: Each operation requires its own EOS tenant/employer capability; snapshot is not execution approval.
# TENANT POSTURE: Tenant/principal source exclusively authenticated context, not request JSON or path.
# FAIL-CLOSED POSTURE: Duplicate/foreign/expired/stale/unauthorized offers never produce an executable batch or external sending intent.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
