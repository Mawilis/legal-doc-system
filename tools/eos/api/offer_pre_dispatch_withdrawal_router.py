"""TITLE: WILSY EOS HR18 independent offer withdrawal API.
VERSION: v1.1.0-ATOMIC-FINANCE-RELEASE
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Offer exception command that requires a dedicated EOS withdraw capability before a reason-bound exact-revision atomic approved-offer withdrawal.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/offer_pre_dispatch_withdrawal_router.py
COLLABORATION / OWNERSHIP: Mounted by hiring_lifecycle_router, TenantAuthorizationContext, offer_pre_dispatch_withdrawal, HiringLifecycleRegistry, PortalInvitationRegistry and delivery outbox.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.1.0-ATOMIC-FINANCE-RELEASE couples authorized withdrawal and source-confirmed Finance budget/FTE release in one transaction.
HISTORICAL CHANGELOG: v1.0.1-ALREADY-EXPOSED-CONFLICT maps suspicious existing sent/accepted source evidence to safe 409 alongside outbox/portal conflicts.\nHISTORICAL CHANGELOG: v1.0.0-PRE-DISPATCH-WITHDRAWAL-IAM introduced independent EOS withdrawal HTTP.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Browser cannot select tenant, principal or delivery state; no external send, public candidate or PII access.
TENANT BOUNDARY: Tenant/principal derived exclusively from independently authorized current EOS context.
AUTHORITY BOUNDARY: Dedicated permission has no implicit Owner fallback; if policy does not grant it, this route stays 403 until separately approved.
FINANCIAL AUTHORITY BOUNDARY: No payroll, IAM, employment, compensation or payment mutation.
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
    HiringLifecycleNotFound, HiringLifecycleRegistryError,
)
from tools.eos.saas.hr.offer_candidate_portal_invitation import OfferPortalInvitationRegistry
from tools.eos.saas.hr.offer_delivery_outbox import OfferDeliveryOutbox
from tools.eos.saas.hr.offer_finance_commitments import (
    OfferFinanceCommitmentRegistry, OfferFundingConflict, OfferFundingError,
)
from tools.eos.saas.hr.offer_pre_dispatch_withdrawal import (
    OfferWithdrawalError, ensure_offer_withdrawal_indexes,
    withdraw_approved_undispatched_offer,
)

router = APIRouter(prefix="/offers", tags=["Governed Offer Exceptions"])
_WITHDRAW = RequireTenantAuthorization(
    "hr:hiring_offer:withdraw", "hr_hiring_offer_withdraw",
    platform_employer_permission_id="platform_employer:hiring_offer:withdraw",
    platform_employer_operation="platform_employer_hiring_offer_withdraw",
)


class WithdrawApprovedOfferRequest(BaseModel):
    """Reason, source revision and request intent only; tenant and actor are EOS authority."""

    model_config = ConfigDict(extra="forbid")
    expected_revision: int = Field(strict=True, ge=1)
    reason: str = Field(min_length=8, max_length=2000)


@router.post("/{offer_id}/withdraw")
def withdraw_approved_offer_before_delivery(
    offer_id: str,
    body: WithdrawApprovedOfferRequest,
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=16, max_length=160),
    context: TenantAuthorizationContext = Depends(_WITHDRAW),
) -> dict[str, object]:
    """Withdraw an approved *undispatched* offer with audited reason and revision.

    This permission is intentionally separate from submit/decide/send. It may
    not be provisioned yet; absence must remain a 403, not Owner fallback.
    Any existing provider outbox intent or candidate portal invitation denies
    withdrawal. Post-delivery rescission requires independent reconciliation.
    """
    db, client = get_database(), get_client()
    if db is None or client is None:
        raise HTTPException(status_code=503, detail="HR18_WITHDRAW_DATABASE_UNAVAILABLE")
    audit = db["hr18_offer_withdrawal_audit"]
    try:
        ensure_offer_withdrawal_indexes(audit)
    except Exception as exc:
        raise HTTPException(status_code=503, detail="HR18_WITHDRAW_AUDIT_INDEX_UNAVAILABLE") from exc
    finance = OfferFinanceCommitmentRegistry(db)
    try:
        finance.ensure_indexes()
    except OfferFundingError as exc:
        raise HTTPException(503, exc.code) from exc

    def command(tx):
        now = datetime.now(timezone.utc)
        persisted, receipt = withdraw_approved_undispatched_offer(
                    registry=HiringLifecycleRegistry(
                        db[CANDIDATE_COLLECTION], db[OFFER_COLLECTION],
                        db[EVENT_COLLECTION],
                    ),
                    delivery_outbox=OfferDeliveryOutbox(
                        db[OfferDeliveryOutbox.COLLECTION],
                        db[OfferDeliveryOutbox.EVENT_COLLECTION],
                    ),
                    invitations=OfferPortalInvitationRegistry(
                        db[OfferPortalInvitationRegistry.COLLECTION],
                    ),
                    audit_collection=audit,
                    tenant_id=context.tenant_id,
                    offer_id=offer_id,
                    actor_principal_id=context.identity.identity_id,
                    expected_revision=body.expected_revision,
                    reason=body.reason,
                    idempotency_key=idempotency_key,
                    now=now, session=tx,
                )
        finance.release(
            tenant_id=context.tenant_id, offer_id=offer_id,
            session=tx, occurred_at=now,
        )
        return persisted, receipt

    try:
        with client.start_session() as session:
            persisted, receipt = session.with_transaction(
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
        raise HTTPException(status_code=403, detail="HR18_WITHDRAW_SOURCE_NOT_ADMITTED") from exc
    except (HiringLifecycleRegistryConflict, OfferWithdrawalError) as exc:
        code = exc.code
        if code in {"HR18_WITHDRAW_SOURCE_STALE", "HIRING_REVISION_CONFLICT",
                    "HIRING_DIVERGENT_COMMAND_REPLAY"}:
            raise HTTPException(status_code=409, detail="HR18_WITHDRAW_REVISION_OR_REPLAY_CONFLICT") from exc
        if code in {"HR18_WITHDRAW_DELIVERY_ALREADY_EXISTS",
                    "HR18_WITHDRAW_PORTAL_INVITATION_EXISTS",
                    "HR18_WITHDRAW_STATE_NOT_ADMITTED",
                    "HR18_WITHDRAW_SOURCE_ALREADY_EXPOSED"}:
            raise HTTPException(status_code=409, detail="HR18_WITHDRAW_NOT_SAFE") from exc
        raise HTTPException(status_code=422, detail="HR18_WITHDRAW_COMMAND_INVALID") from exc
    except HiringLifecycleRegistryError as exc:
        raise HTTPException(status_code=503, detail="HR18_WITHDRAW_SOURCE_UNAVAILABLE") from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="HR18_WITHDRAW_TRANSACTION_UNAVAILABLE") from exc
    return {
        "offer_id": persisted.offer_id,
        "status": persisted.status.value,
        "revision": persisted.revision,
        "action": "OFFER_WITHDRAWN",
        "audit_sha3_512": receipt.command_sha3_512,
        "occurred_at": receipt.occurred_at.isoformat(),
        "delivery_cancelled": False,
        "candidate_accepted": False,
        "employee_admitted": False,
    }


# ARTIFACT: tools/eos/api/offer_pre_dispatch_withdrawal_router.py
# VERSION: v1.1.0-ATOMIC-FINANCE-RELEASE
# AUTHORITY BOUNDARY: Requires newly independently admitted withdraw IAM; not a maker-checker substitute or provider rescission.
# TENANT POSTURE: Current authenticated tenant/principal only; all persistence queries remain exact tenant.
# FAIL-CLOSED POSTURE: Sending intent, invitation, stale offer or unapproved permission denies; no production fallback.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
