"""TITLE: WILSY HR18 independently authorized reconciled offer expiry API.
VERSION: v1.1.0-ATOMIC-RECONCILED-FINANCE-RELEASE
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Expire exact-tenant signed-offer candidate access only after verified terminal dispatch outcome, current invitation reconciliation and expiry time.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/offer_reconciled_expiration_router.py
COLLABORATION / OWNERSHIP: Mounted by hiring_lifecycle_router, RequireTenantAuthorization, offer_reconciled_expiration and Mongo transactional offer source.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.1.0-ATOMIC-RECONCILED-FINANCE-RELEASE couples authenticated terminal offer expiry to Finance budget and FTE release in the same Mongo transaction.
HISTORICAL CHANGELOG: v1.0.0-SENT-OFFER-EXPIRY-IAM-ROUTE adds separately IAM-gated expiry requiring sent source, terminal outbox, due date, revision and portal reconciliation, returning no false recipient recall or admission.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC2 CC7.2.
SECURITY / PRIVACY POSTURE: No exposed candidate token/provider ID, tenant or principal request body.
TENANT BOUNDARY: Current EOS authenticated tenant/principal only; all reads and writes bound to tenant Mongo transaction.
AUTHORITY BOUNDARY: Dedicated expiry permission must be independently assigned to an authorized principal/service. No Owner fallback or inherited send permission.
FINANCIAL AUTHORITY BOUNDARY: No payroll, employee or payment execution.
"""
from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Header, HTTPException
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
    HiringLifecycleRegistry, HiringLifecycleRegistryConflict,
    HiringLifecycleRegistryError, HiringLifecycleNotFound,
)
from tools.eos.saas.hr.offer_delivery_outbox import OfferDeliveryOutbox
from tools.eos.saas.hr.offer_finance_commitments import (
    OfferFinanceCommitmentRegistry, OfferFundingConflict, OfferFundingError,
)
from tools.eos.saas.hr.offer_candidate_portal_invitation import OfferPortalInvitationRegistry
from tools.eos.saas.hr.offer_reconciled_expiration import (
    OfferExpirationError, ensure_offer_expiration_indexes,
    expire_reconciled_sent_offer,
)

router = APIRouter(prefix="/offers", tags=["Governed Offer Exceptions"])
_EXPIRE = RequireTenantAuthorization(
    "hr:hiring_offer:expire", "hr_hiring_offer_expire",
    platform_employer_permission_id="platform_employer:hiring_offer:expire",
    platform_employer_operation="platform_employer_hiring_offer_expire",
)


class ExpireOfferRequest(BaseModel):
    """Exact source revision, no candidate/tenant/provider or delivery assertions."""

    model_config = ConfigDict(extra="forbid")
    expected_revision: int = Field(strict=True, ge=1)


@router.post("/{offer_id}/expire")
def expire_offer_after_receipt_reconciliation(
    offer_id: str,
    body: ExpireOfferRequest,
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=16, max_length=160),
    context: TenantAuthorizationContext = Depends(_EXPIRE),
) -> dict[str, object]:
    """Expire due SENT offer only after terminal outbox and portal reconciliation.

    No EOS actor receives this capability by virtue of being Owner, checker
    or sender. Prior provider acceptance, pending work or uncertain delivery
    denies expiry until independently reconciled. Historic recipient delivery
    is never marked recalled. Caller does not set occurred_at.
    """
    db, client = get_database(), get_client()
    if db is None or client is None:
        raise HTTPException(503, "HR18_EXPIRY_DATABASE_UNAVAILABLE")
    audit = db["hr18_offer_expiration_audit"]
    try:
        ensure_offer_expiration_indexes(audit)
    except Exception as exc:
        raise HTTPException(503, "HR18_EXPIRY_AUDIT_INDEX_UNAVAILABLE") from exc
    finance = OfferFinanceCommitmentRegistry(db)
    try:
        finance.ensure_indexes()
    except OfferFundingError as exc:
        raise HTTPException(503, exc.code) from exc

    def command(tx):
        now = datetime.now(timezone.utc)
        expired, receipt = expire_reconciled_sent_offer(
                    registry=HiringLifecycleRegistry(
                        db[CANDIDATE_COLLECTION], db[OFFER_COLLECTION],
                        db[EVENT_COLLECTION],
                    ),
                    outbox=OfferDeliveryOutbox(
                        db[OfferDeliveryOutbox.COLLECTION],
                        db[OfferDeliveryOutbox.EVENT_COLLECTION],
                    ),
                    invitations=OfferPortalInvitationRegistry(
                        db[OfferPortalInvitationRegistry.COLLECTION],
                    ),
                    audit_collection=audit,
                    tenant_id=context.tenant_id, offer_id=offer_id,
                    actor_principal_id=context.identity.identity_id,
                    expected_revision=body.expected_revision,
                    idempotency_key=idempotency_key,
                    now=now, session=tx,
                )
        finance.release(
            tenant_id=context.tenant_id, offer_id=offer_id,
            session=tx, occurred_at=now,
        )
        return expired, receipt

    try:
        with client.start_session() as session:
            expired, receipt = session.with_transaction(
                command,
                read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority", j=True),
                read_preference=ReadPreference.PRIMARY,
            )
    except OfferFundingConflict as exc:
        raise HTTPException(409, exc.code) from exc
    except OfferFundingError as exc:
        raise HTTPException(503, exc.code) from exc
    except HiringLifecycleNotFound as exc:
        raise HTTPException(403, "HR18_EXPIRY_SOURCE_NOT_ADMITTED") from exc
    except (OfferExpirationError, HiringLifecycleRegistryConflict) as exc:
        if exc.code in {"HR18_EXPIRY_SOURCE_STALE", "HIRING_REVISION_CONFLICT",
                        "HIRING_DIVERGENT_COMMAND_REPLAY"}:
            raise HTTPException(409, "HR18_EXPIRY_REVISION_OR_REPLAY_CONFLICT") from exc
        if exc.code in {
            "HR18_EXPIRY_TOO_EARLY", "HR18_EXPIRY_STATE_NOT_ADMITTED",
            "HR18_EXPIRY_TRANSPORT_NOT_RECONCILED",
            "HR18_EXPIRY_DELIVERY_SOURCE_MISMATCH",
            "HR18_EXPIRY_RECIPIENT_RECEIPT_MISSING",
            "HR18_EXPIRY_PORTAL_SOURCE_STALE",
        }:
            raise HTTPException(409, "HR18_EXPIRY_NOT_RECONCILED") from exc
        raise HTTPException(422, "HR18_EXPIRY_COMMAND_INVALID") from exc
    except HiringLifecycleRegistryError as exc:
        raise HTTPException(503, "HR18_EXPIRY_SOURCE_UNAVAILABLE") from exc
    except Exception as exc:
        raise HTTPException(503, "HR18_EXPIRY_TRANSACTION_UNAVAILABLE") from exc
    return {
        "offer_id": expired.offer_id,
        "status": expired.status.value,
        "revision": expired.revision,
        "provider_delivery_outcome": receipt.provider_delivery_outcome,
        "portal_invitation_revoked": receipt.portal_invitation_revoked,
        "audit_sha3_512": receipt.command_sha3_512,
        "occurred_at": receipt.occurred_at.isoformat(),
        "recipient_delivery_recalled": False,
        "candidate_accepted": False,
        "employee_admitted": False,
    }


# ARTIFACT: tools/eos/api/offer_reconciled_expiration_router.py
# VERSION: v1.1.0-ATOMIC-RECONCILED-FINANCE-RELEASE
# AUTHORITY BOUNDARY: Independent expiry IAM required; provider or sender status is not an IAM grant.
# TENANT POSTURE: Exact authenticated tenant only, one caller-owned snapshot transaction.
# FAIL-CLOSED POSTURE: Missing/uncertain outbox, stale revision, premature date, incompatible invitation or forged body rejects.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
