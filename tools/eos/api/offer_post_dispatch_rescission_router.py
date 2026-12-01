"""TITLE: WILSY HR18 exact-tenant post-dispatch rescission HTTP boundary.
VERSION: v1.0.0-INDEPENDENT-RESCISSION-IAM-ROUTE
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Admit reason-bound post-dispatch administrative rescission only with independent EOS capability and exact source, receipt, candidate portal and audit transaction.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/offer_post_dispatch_rescission_router.py
COLLABORATION / OWNERSHIP: Hiring router composition, TenantAuthorizationContext, canonical HR18 rescission domain, MongoDB registry and private audit.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.0.0-INDEPENDENT-RESCISSION-IAM-ROUTE introduces separately authorized rescind command without forged transport, identity, date or tenant fields.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Protected reason audit; no identity, provider or candidate recipient data disclosed.
TENANT BOUNDARY: Authenticated tenant and principal only; all state in caller-owned snapshot transaction.
AUTHORITY BOUNDARY: No Owner fallback, automatic grant, legal notification, identity, signature, admission or payroll authority.
FINANCIAL AUTHORITY BOUNDARY: None.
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
from tools.eos.saas.hr.offer_candidate_portal_invitation import OfferPortalInvitationRegistry
from tools.eos.saas.hr.offer_post_dispatch_rescission import (
    AUDIT_COLLECTION, OfferRescissionError, ensure_offer_rescission_indexes,
    rescind_reconciled_sent_offer,
)

router = APIRouter(prefix="/offers", tags=["Governed Offer Exceptions"])
_RESCIND = RequireTenantAuthorization(
    "hr:hiring_offer:rescind", "hr_hiring_offer_rescind",
    platform_employer_permission_id="platform_employer:hiring_offer:rescind",
    platform_employer_operation="platform_employer_hiring_offer_rescind",
)


class RescindOfferRequest(BaseModel):
    """Required source revision and substantive reason; all authority comes from session."""

    model_config = ConfigDict(extra="forbid")
    expected_revision: int = Field(strict=True, ge=1)
    reason: str = Field(min_length=8, max_length=2000)


@router.post("/{offer_id}/rescind")
def rescind_offer_after_receipt_reconciliation(
    offer_id: str,
    body: RescindOfferRequest,
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=16, max_length=160),
    context: TenantAuthorizationContext = Depends(_RESCIND),
) -> dict[str, object]:
    """Record canonical unanswered SENT-offer rescission after terminal source evidence.

    An administrative rescission is not cancellation of a delivered email or
    proof of legal notice. Separate rights/admission must authorize it; absent
    rights are denied by EOS before persistence. Transport uncertainty is a
    business conflict, never a successful cancellation.
    """
    db, client = get_database(), get_client()
    if db is None or client is None:
        raise HTTPException(503, "HR18_RESCIND_DATABASE_UNAVAILABLE")
    audit = db[AUDIT_COLLECTION]
    try:
        ensure_offer_rescission_indexes(audit)
    except Exception as exc:
        raise HTTPException(503, "HR18_RESCIND_AUDIT_INDEX_UNAVAILABLE") from exc
    try:
        with client.start_session() as session:
            updated, receipt = session.with_transaction(
                lambda tx: rescind_reconciled_sent_offer(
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
                    reason=body.reason, idempotency_key=idempotency_key,
                    now=datetime.now(timezone.utc), session=tx,
                ),
                read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority", j=True),
                read_preference=ReadPreference.PRIMARY,
            )
    except HiringLifecycleNotFound as exc:
        raise HTTPException(403, "HR18_RESCIND_SOURCE_NOT_ADMITTED") from exc
    except (OfferRescissionError, HiringLifecycleRegistryConflict) as exc:
        if exc.code in {
            "HR18_RESCIND_SOURCE_STALE", "HIRING_REVISION_CONFLICT",
            "HIRING_DIVERGENT_COMMAND_REPLAY", "HR18_RESCIND_CONCURRENT_CONFLICT",
        }:
            raise HTTPException(409, "HR18_RESCIND_REVISION_OR_REPLAY_CONFLICT") from exc
        if exc.code in {
            "HR18_RESCIND_STATE_NOT_ADMITTED",
            "HR18_RESCIND_OFFER_ALREADY_EXPIRED",
            "HR18_RESCIND_TRANSPORT_NOT_RECONCILED",
            "HR18_RESCIND_DELIVERY_SOURCE_MISMATCH",
            "HR18_RESCIND_RECIPIENT_RECEIPT_MISSING",
            "HR18_RESCIND_INVITATION_SOURCE_MISMATCH",
        }:
            raise HTTPException(409, "HR18_RESCIND_NOT_RECONCILED") from exc
        raise HTTPException(422, "HR18_RESCIND_COMMAND_INVALID") from exc
    except HiringLifecycleRegistryError as exc:
        raise HTTPException(503, "HR18_RESCIND_SOURCE_UNAVAILABLE") from exc
    except Exception as exc:
        raise HTTPException(503, "HR18_RESCIND_TRANSACTION_UNAVAILABLE") from exc
    return {
        "offer_id": updated.offer_id, "status": updated.status.value,
        "revision": updated.revision, "delivery_outcome": receipt.delivery_outcome,
        "portal_invitation_revoked": receipt.portal_invitation_revoked,
        "audit_sha3_512": receipt.command_sha3_512,
        "occurred_at": receipt.occurred_at.isoformat(),
        "recipient_delivery_recalled": False,
        "legal_notice_delivered": False,
        "candidate_accepted": False, "employee_admitted": False,
    }


# ARTIFACT: tools/eos/api/offer_post_dispatch_rescission_router.py
# VERSION: v1.0.0-INDEPENDENT-RESCISSION-IAM-ROUTE
# AUTHORITY BOUNDARY: Separate rescission IAM; no sender, Owner, candidate or legal notice authority is inferred.
# TENANT POSTURE: Authenticated tenant and principal, caller-owned majority transaction only.
# FAIL-CLOSED POSTURE: Stale source, uncertain delivery, expired offer, forged body or absent rights denied.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
