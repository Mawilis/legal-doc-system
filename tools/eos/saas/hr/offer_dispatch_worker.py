"""TITLE: WILSY EOS protected offer dispatch worker composition.
VERSION: v1.0.2-BSON-UTC-LEASE-READBACK
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Admit one dedicated AWS role, claim a tenant-bound delivery intent, check protected source, call SES once, and persist provider result.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/offer_dispatch_worker.py
COLLABORATION / OWNERSHIP: Dedicated worker scheduler, EOS protected applicant source loader, signed candidate offer custody and live portal verifier.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.0.2-BSON-UTC-LEASE-READBACK restores UTC at the trusted MongoDB lease readback before strict provider clock verification, preserving fail-closed external inputs.
HISTORICAL CHANGELOG: v1.0.1-PYMONGO-CLIENT-ADMISSION admits PyMongo 4.x clients by explicit None check without unsafe truthiness or bypassing worker identity.\nHISTORICAL CHANGELOG: v1.0.0-EXACT-ROLE-OFFER-DISPATCH-WORKER enforces exact IAM role assumption, transactionally durable outbox claims, pre-provider source validation and no auto-retry of uncertain SES side effects.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; AWS SES.
SECURITY / PRIVACY POSTURE: Does not log recipient PII or token; source loader must verify live portal, contact consent and signed exact-version offer custody.
TENANT BOUNDARY: Every claim/read/receipt uses exact supplied tenant and offer.
AUTHORITY BOUNDARY: Dedicated STS role cannot be substituted by Owner/HR browser JWT; worker has no API route or default scheduler.
FINANCIAL AUTHORITY BOUNDARY: None.
"""

from __future__ import annotations

from datetime import datetime, timezone
import re
from typing import Any, Callable

from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.saas.hr.offer_delivery_outbox import OfferDeliveryOutbox, OfferDeliveryOutboxError
from tools.eos.saas.hr.offer_ses_dispatch_adapter import (
    OfferSesDispatchError, VerifiedOfferNoticeSource, submit_offer_notice_to_ses,
)


class OfferDispatchWorkerError(RuntimeError):
    """Structured delivery worker admission/source/transaction failure."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


class OfferDispatchWorker:
    """Dispatch a single authorized secure-portal notice under an IAM-isolated worker.

    Not exposed to a browser or tenant user. Requires an independently deployed
    dedicated worker role, provisioned SES sender/config set, and a verified
    protected source resolver. Does not create candidate portal or authority.
    """

    def __init__(self, *, mongo_client: Any, database: Any,
                 sts_client: Any, ses_client: Any, region: str,
                 expected_role_arn: str,
                 resolve_verified_source: Callable[..., VerifiedOfferNoticeSource]) -> None:
        self.client = mongo_client
        self.db = database
        self.sts = sts_client
        self.ses = ses_client
        self.region = region
        self.expected_role_arn = expected_role_arn
        self.source_resolver = resolve_verified_source
        if mongo_client is None or database is None or sts_client is None or ses_client is None:
            raise OfferDispatchWorkerError("OFFER_WORKER_DEPENDENCY_UNAVAILABLE")
        if not callable(resolve_verified_source):
            raise OfferDispatchWorkerError("OFFER_WORKER_VERIFIED_SOURCE_RESOLVER_REQUIRED")
        if not isinstance(expected_role_arn, str) or not re.fullmatch(
            r"arn:aws:iam::[0-9]{12}:role/[A-Za-z0-9+=,.@_/-]{4,180}", expected_role_arn,
        ):
            raise OfferDispatchWorkerError("OFFER_WORKER_ROLE_CONFIGURATION_INVALID")
        if not isinstance(region, str) or not re.fullmatch(r"[a-z]{2}-[a-z]+-[0-9]", region):
            raise OfferDispatchWorkerError("OFFER_WORKER_REGION_INVALID")

    def _verify_role(self) -> str:
        """Demand one exact dedicated assumed IAM role before any database claim."""
        try:
            observed = self.sts.get_caller_identity()
        except Exception as exc:
            raise OfferDispatchWorkerError("OFFER_WORKER_STS_UNAVAILABLE") from exc
        account = self.expected_role_arn.split(":")[4]
        role_name = self.expected_role_arn.split("role/", 1)[1].rsplit("/", 1)[-1]
        observed_arn = observed.get("Arn") if isinstance(observed, dict) else None
        if (not isinstance(observed, dict) or observed.get("Account") != account
            or not isinstance(observed_arn, str)
            or not observed_arn.startswith(f"arn:aws:sts::{account}:assumed-role/{role_name}/")):
            raise OfferDispatchWorkerError("OFFER_WORKER_EXACT_IAM_ROLE_DENIED")
        return observed_arn

    def _tx(self, callback: Callable[[Any], Any]) -> Any:
        """Use journaled majority transaction for each atomic persistence stage."""
        with self.client.start_session() as session:
            return session.with_transaction(
                callback,
                read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority", j=True),
                read_preference=ReadPreference.PRIMARY,
            )

    def process_one(self, *, tenant_id: str, offer_id: str,
                    worker_id: str, now: datetime) -> dict[str, Any]:
        """Attempt one offer message after exact IAM/tenant/source admission.

        The first transaction claims due intent. The second transaction loads
        only protected source records using the caller-injected verified source
        resolver; source data remains private. SES is called exactly once
        outside MongoDB transactions. The third transaction records provider
        acceptance, or quarantine after a known ambiguous failure. If source
        resolution fails before the provider call, only a proven no-send retry
        is permitted. Persistence failures after SES success are NOT retried:
        an expired lease will be quarantined by reconciliation.
        """
        self._verify_role()
        if not isinstance(now, datetime) or now.tzinfo is None or now.utcoffset() is None:
            raise OfferDispatchWorkerError("OFFER_WORKER_CLOCK_INVALID")
        store = OfferDeliveryOutbox(
            self.db[OfferDeliveryOutbox.COLLECTION],
            self.db[OfferDeliveryOutbox.EVENT_COLLECTION],
        )
        claim = self._tx(lambda session: store.claim(
            tenant_id=tenant_id, offer_id=offer_id,
            worker_id=worker_id, now=now, session=session,
        ))
        if claim is None:
            return {"tenant_id": tenant_id, "offer_id": offer_id,
                    "state": "NOT_DUE_OR_NOT_AUTHORIZED", "provider_accepted": False,
                    "recipient_delivered": False}
        # PyMongo's default BSON decoding returns naive UTC datetimes. Restore
        # explicit UTC only at this trusted MongoDB read boundary. The SES
        # adapter still rejects any other naive/unknown caller-supplied clock.
        lease = claim.get("lease_expires_at")
        if isinstance(lease, datetime) and lease.tzinfo is None:
            claim = {**claim, "lease_expires_at": lease.replace(tzinfo=timezone.utc)}
        try:
            source = self._tx(lambda session: self.source_resolver(
                tenant_id=tenant_id, offer_id=offer_id, claim=claim, session=session,
            ))
            if not isinstance(source, VerifiedOfferNoticeSource):
                raise OfferDispatchWorkerError("OFFER_WORKER_SOURCE_NOT_VERIFIED")
        except Exception as exc:
            try:
                state = self._tx(lambda session: store.retry_or_dead_letter(
                    tenant_id=tenant_id, offer_id=offer_id,
                    worker_id=worker_id, reason_code="PREPROVIDER_SOURCE_UNAVAILABLE",
                    failure_classification="BEFORE_PROVIDER_CALL",
                    now=now, session=session,
                ))
            except Exception as failure:
                raise OfferDispatchWorkerError("OFFER_WORKER_SOURCE_FAILURE_NOT_RECORDED") from failure
            return {"tenant_id": tenant_id, "offer_id": offer_id,
                    "state": state["state"], "recipient_delivered": False,
                    "provider_accepted": False}
        try:
            result = submit_offer_notice_to_ses(
                claim=claim, source=source, ses_client=self.ses,
                configured_region=self.region, now=now,
            )
        except OfferSesDispatchError as exc:
            if exc.code == "OFFER_SES_PROVIDER_OUTCOME_UNCERTAIN":
                try:
                    state = self._tx(lambda session: store.mark_provider_outcome_uncertain(
                        tenant_id=tenant_id, offer_id=offer_id,
                        worker_id=worker_id, now=now, session=session,
                    ))
                except Exception as failure:
                    raise OfferDispatchWorkerError("OFFER_WORKER_AMBIGUOUS_RESULT_NOT_RECORDED") from failure
                return {"tenant_id": tenant_id, "offer_id": offer_id,
                        "state": state["state"], "provider_accepted": False,
                        "recipient_delivered": False}
            state = self._tx(lambda session: store.retry_or_dead_letter(
                tenant_id=tenant_id, offer_id=offer_id,
                worker_id=worker_id, reason_code="PROVIDER_NOT_CALLED",
                failure_classification="BEFORE_PROVIDER_CALL",
                now=now, session=session,
            ))
            return {"tenant_id": tenant_id, "offer_id": offer_id,
                    "state": state["state"], "provider_accepted": False,
                    "recipient_delivered": False}
        # No automatic retry here if provider accepted but MongoDB readback
        # is unavailable; reconcile the expired lease instead.
        state = self._tx(lambda session: store.provider_accepted(
            tenant_id=tenant_id, offer_id=offer_id,
            worker_id=worker_id, provider_message_id=result["provider_message_id"],
            now=now, session=session,
        ))
        return {"tenant_id": tenant_id, "offer_id": offer_id,
                "state": state["state"], "provider_accepted": True,
                "recipient_delivered": False}


# ARTIFACT: tools/eos/saas/hr/offer_dispatch_worker.py
# VERSION: v1.0.2-BSON-UTC-LEASE-READBACK
# AUTHORITY BOUNDARY: Independent exact IAM assumed-role admission; no browser route.
# TENANT POSTURE: Worker claims and receipts restricted by exact tenant and offer.
# FAIL-CLOSED POSTURE: No verified portal/contact/document means no SES call; ambiguous outcome quarantined.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
