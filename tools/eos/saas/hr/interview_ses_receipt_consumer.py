"""TITLE: WILSY EOS authenticated SES interview delivery receipt consumer.
VERSION: v1.0.0-HR19-EVENTBRIDGE-PROVIDER-RECEIPTS
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Match dedicated-role SES EventBridge delivery/bounce evidence to
    exact opaque invitation correlation and provider-assigned message ID.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/interview_ses_receipt_consumer.py
COLLABORATION / OWNERSHIP: Dedicated trusted AWS EventBridge target/worker,
    SES sending configuration and canonical interview invitation outbox.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.0.0-HR19-EVENTBRIDGE-PROVIDER-RECEIPTS records actual provider
    server delivery/bounce events only after account, region, role, sender,
    opaque routing and message-ID verification, with immutable replay.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; AWS SES event publishing.
SECURITY / PRIVACY POSTURE: No recipient address, event payload or token stored
    in events/logs. Delivery is provider recipient-mail-server receipt, not inbox read.
TENANT BOUNDARY: Only an independently authenticated dual opaque source key
    resolves the tenant; subsequent writes are exact-tenant.
AUTHORITY BOUNDARY: Private worker, not public HTTP; no browser-submitted
    provider status and no candidate RSVP inference.
FINANCIAL AUTHORITY BOUNDARY: No payment or employment commitment.
TRANSACTION BOUNDARY: Caller-owned MongoDB majority/snapshot receipt transaction.
"""
from __future__ import annotations

from hashlib import sha3_512
import re
from typing import Any, Mapping

from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.saas.hr.interview_invitation_outbox import (
    InterviewInvitationOutbox, COLLECTION as INVITATIONS,
    EVENT_COLLECTION as INVITATION_EVENTS,
)

VERSION = "v1.0.0-HR19-EVENTBRIDGE-PROVIDER-RECEIPTS"
_ROUTING = re.compile(r"^[a-f0-9]{32}$")
_EVENT = re.compile(r"^[A-Za-z0-9._:-]{4,160}$")


class InterviewSesReceiptError(RuntimeError):
    """Non-enumerating provider receipt trust or persistence failure."""

    def __init__(self, code: str) -> None:
        """Never echo message data or recipient identity."""
        self.code = code
        super().__init__(code)


class InterviewSesReceiptConsumer:
    """Dedicated worker-only receipt verifier, not a public webhook endpoint.

    Amazon SES EventBridge is best-effort and can deliver repeated events.
    Absence of provider delivery event must remain unverified rather than
    inferred after time; duplicate event IDs replay the recorded receipt.
    """

    def __init__(
        self, *, mongo_client: Any, database: Any, sts_client: Any,
        expected_role_arn: str, region: str,
        tenant_sender_policies: Mapping[str, Mapping[str, object]],
    ) -> None:
        """Bind configured AWS account, dedicated role and approved tenant sender."""
        if any(v is None for v in (mongo_client,database,sts_client)):
            raise InterviewSesReceiptError("INTERVIEW_RECEIPT_DEPENDENCY_UNAVAILABLE")
        if (not isinstance(expected_role_arn,str)
            or not re.fullmatch(r"arn:aws:iam::[0-9]{12}:role/[A-Za-z0-9+=,.@_/-]{4,180}",expected_role_arn)
            or not isinstance(region,str) or not re.fullmatch(r"[a-z]{2}-[a-z]+-[0-9]",region)
            or not isinstance(tenant_sender_policies,Mapping)):
            raise InterviewSesReceiptError("INTERVIEW_RECEIPT_CONFIGURATION_INVALID")
        self.client=mongo_client
        self.db=database
        self.sts=sts_client
        self.role=expected_role_arn
        self.region=region
        self.policies=tenant_sender_policies

    def _verify_role(self) -> str:
        """Require exact dedicated AWS assumed role, never browser Owner IAM."""
        try:
            source=self.sts.get_caller_identity()
        except Exception as error:
            raise InterviewSesReceiptError("INTERVIEW_RECEIPT_STS_UNAVAILABLE") from error
        account=self.role.split(":")[4]
        role=self.role.split("role/",1)[1].split("/")[-1]
        arn=source.get("Arn") if isinstance(source,dict) else None
        if (not isinstance(source,dict) or source.get("Account")!=account
            or not isinstance(arn,str)
            or not arn.startswith(f"arn:aws:sts::{account}:assumed-role/{role}/")):
            raise InterviewSesReceiptError("INTERVIEW_RECEIPT_WORKER_ROLE_DENIED")
        return arn

    def _tx(self,callback):
        """Run one transaction with majority-journaled exact-scope receipts."""
        with self.client.start_session() as session:
            return session.with_transaction(
                callback,read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority",j=True),
                read_preference=ReadPreference.PRIMARY,
            )

    def process_event(self, event: Mapping[str,object]) -> dict[str,object]:
        """Process AWS-provenanced SES Delivery/Bounce; no speculative read receipts."""
        actor=self._verify_role()
        if not isinstance(event,Mapping):
            raise InterviewSesReceiptError("INTERVIEW_RECEIPT_EVENT_INVALID")
        expected_account=self.role.split(":")[4]
        kind=event.get("detail-type")
        detail=event.get("detail")
        expected_type={"Email Delivered":"Delivery","Email Bounced":"Bounce"}.get(kind)
        if (event.get("source")!="aws.ses" or event.get("region")!=self.region
            or event.get("account")!=expected_account
            or expected_type is None or not isinstance(detail,Mapping)
            or detail.get("eventType")!=expected_type):
            raise InterviewSesReceiptError("INTERVIEW_RECEIPT_EVENT_TRUST_DENIED")
        mail=detail.get("mail")
        event_id=event.get("id")
        if not isinstance(mail,Mapping) or not isinstance(event_id,str) or _EVENT.fullmatch(event_id) is None:
            raise InterviewSesReceiptError("INTERVIEW_RECEIPT_EVENT_SCHEMA_INVALID")
        message_id=mail.get("messageId")
        tags=mail.get("tags")
        correlation=tags.get("interview-correlation") if isinstance(tags,Mapping) else None
        if (not isinstance(message_id,str) or not 4<=len(message_id)<=255
            or not isinstance(correlation,list) or len(correlation)!=1
            or not isinstance(correlation[0],str) or _ROUTING.fullmatch(correlation[0]) is None
            or mail.get("sendingAccountId")!=expected_account):
            raise InterviewSesReceiptError("INTERVIEW_RECEIPT_ROUTING_INVALID")
        if kind=="Email Delivered" and not isinstance(detail.get("delivery"),Mapping):
            raise InterviewSesReceiptError("INTERVIEW_RECEIPT_DELIVERY_SOURCE_MISSING")
        if kind=="Email Bounced" and not isinstance(detail.get("bounce"),Mapping):
            raise InterviewSesReceiptError("INTERVIEW_RECEIPT_BOUNCE_SOURCE_MISSING")

        def admit(tx):
            """Resolve only private opaque dual-key route after AWS trust admission."""
            row=self.db[INVITATIONS].find_one({
                "receipt_correlation":correlation[0],
                "provider_message_id":message_id,
            },session=tx)
            if not isinstance(row,dict):
                raise InterviewSesReceiptError("INTERVIEW_RECEIPT_SOURCE_NOT_FOUND")
            tenant=row.get("tenant_id")
            invitation_id=row.get("invitation_id")
            if not isinstance(tenant,str) or not isinstance(invitation_id,str):
                raise InterviewSesReceiptError("INTERVIEW_RECEIPT_SOURCE_INVALID")
            approved=self.policies.get(tenant)
            if (not isinstance(approved,Mapping) or approved.get("status")!="LIVE_VERIFIED"
                or approved.get("sender_email")!=mail.get("source")
                or sha3_512((tenant+"|"+invitation_id).encode()).hexdigest()[:32]
                    !=correlation[0]):
                raise InterviewSesReceiptError("INTERVIEW_RECEIPT_TENANT_SENDER_INVALID")
            events=self.db[INVITATION_EVENTS]
            key="ses-event-"+event_id
            prior=events.find_one({
                "tenant_id":tenant,"idempotency_key":key,
            },session=tx)
            if prior is not None:
                if (prior.get("invitation_id")!=invitation_id
                    or prior.get("action") != (
                        "RECIPIENT_DELIVERED" if kind=="Email Delivered" else "DELIVERY_FAILED"
                    )):
                    raise InterviewSesReceiptError("INTERVIEW_RECEIPT_DIVERGENT_REPLAY")
                return dict(prior["receipt"])
            outbox=InterviewInvitationOutbox(
                self.db[INVITATIONS],self.db[INVITATION_EVENTS],
            )
            current=outbox.get(
                tenant_id=tenant,invitation_id=invitation_id,session=tx,
            )
            if current["status"]!="PROVIDER_ACCEPTED":
                raise InterviewSesReceiptError("INTERVIEW_RECEIPT_SOURCE_NOT_ACCEPTED")
            target="RECIPIENT_DELIVERED" if kind=="Email Delivered" else "DELIVERY_FAILED"
            return outbox.record_receipt(
                tenant_id=tenant,invitation_id=invitation_id,
                expected_revision=current["revision"],
                target_status=target,verified_source="VERIFIED_PROVIDER",
                verified_actor_reference=actor,
                receipt_reference=event_id,
                idempotency_key=key,session=tx,
            )

        try:
            result=self._tx(admit)
        except InterviewSesReceiptError:
            raise
        except Exception as error:
            raise InterviewSesReceiptError("INTERVIEW_RECEIPT_PERSISTENCE_UNAVAILABLE") from error
        return {"status":result["status"],"receipt_recorded":True,
                "recipient_delivered":result["status"]=="RECIPIENT_DELIVERED",
                "candidate_confirmed":False}


# ARTIFACT: tools/eos/saas/hr/interview_ses_receipt_consumer.py
# VERSION: v1.0.0-HR19-EVENTBRIDGE-PROVIDER-RECEIPTS
# AUTHORITY BOUNDARY: Dedicated role + verified SES event, no public HTTP grant.
# TENANT POSTURE: Opaque dual route then exact-tenant immutable receipt.
# FAIL-CLOSED POSTURE: Unknown/provider-ambiguous events cannot claim delivery.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
