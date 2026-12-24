"""TITLE: WILSY EOS candidate activation private SES dispatch worker.
VERSION: v1.0.3-CANDIDATE-ACTIVATION-SES-WORKER
AUTHORITY: Dedicated assumed-role transport worker; no candidate activation or delivery truth.
EPITOME: Lease the encrypted recipient/challenge envelope, revalidate current notice and sender authority plus live SES gates, then persist provider acceptance.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/candidate_activation_ses_worker.py
COLLABORATION / OWNERSHIP: WILSY EOS candidate activation, AWS SES/SQS, KMS and IAM owners.
CERTIFICATION / UPDATE DATE: 2026-12-10.
CHANGELOG: v1.0.3-CANDIDATE-ACTIVATION-SES-WORKER resolves recipient contact evidence from the encrypted envelope and current authorization record without an applicant-profile resolver; v1.0.2-CANDIDATE-ACTIVATION-SES-WORKER adds the mandatory financial authority boundary metadata; v1.0.1-CANDIDATE-ACTIVATION-SES-WORKER makes the protected-source resolver optional at the Python signature boundary so missing configuration returns the stable SOURCE_RESOLVER_REQUIRED error; v1.0.0 adds private SQS worker with exact role verification and commit-before-ack semantics.
COMPLIANCE: POPIA section 19; GDPR Article 32; AWS SES/SQS/KMS.
SECURITY / PRIVACY POSTURE: No raw queue body, token or recipient PII in logs/results.
TENANT BOUNDARY: Canonical WILSY employer tenant only; exact outbox source correlation.
AUTHORITY BOUNDARY: Worker revalidates purpose-specific notice authorization, recipient/contact evidence, sender policy and live SES identity; it never decrypts applicant profiles.
TRANSACTION BOUNDARY: Claim/KMS decrypt and provider acceptance are separate majority transactions around SES side effect.
FINANCIAL AUTHORITY BOUNDARY: None; Kennel EOS remains exclusive.
FINANCIAL EXECUTION AUTHORITY: None.
"""
from __future__ import annotations
from datetime import datetime,timezone
import json,re
from typing import Any,Mapping

from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern
from urllib.parse import urlencode

from tools.eos.saas.domain.headcount_requisition import WILSY_COMPANY_TENANT_ID
from tools.eos.saas.hr.candidate_activation_delivery_outbox import (
    CandidateActivationDeliveryOutbox,CandidateActivationOutboxError)
from tools.eos.saas.hr.candidate_activation_ses_dispatch_adapter import (
    VerifiedCandidateActivationNoticeSource,submit_candidate_activation_notice_to_ses,
    CandidateActivationSesDispatchError)
from tools.eos.saas.hr.candidate_activation_notice_authority import (
    AUTHORIZATION_COLLECTION, SENDER_POLICY_COLLECTION,
    CandidateActivationNoticeAuthorityRegistry, CandidateActivationNoticeAuthorityError,
)

class CandidateActivationSesWorkerError(RuntimeError):
    def __init__(self,code:str):
        self.code=code
        super().__init__(code)

class CandidateActivationSesDispatchWorker:
    """Private SQS consumer. It never reads or decrypts the applicant profile.

    The encrypted notice envelope contains the recipient and profile binding.
    Immediately before SES, this worker re-reads the purpose-specific
    authorization and sender policy, including recipient digest and
    contact-source evidence, in a majority snapshot transaction.
    """
    def __init__(self,*,mongo_client:Any,database:Any,sqs_client:Any,sts_client:Any,
        ses_client:Any,queue_url:str,expected_role_arn:str,expected_region:str,
        worker_id:str):
        if any(x is None for x in (mongo_client,database,sqs_client,sts_client,ses_client)):
            raise CandidateActivationSesWorkerError("CANDIDATE_ACTIVATION_WORKER_DEPENDENCY_UNAVAILABLE")
        if not isinstance(queue_url,str) or not queue_url.startswith("https://sqs."):
            raise CandidateActivationSesWorkerError("CANDIDATE_ACTIVATION_WORKER_QUEUE_INVALID")
        if not isinstance(expected_role_arn,str) or re.fullmatch(
            r"arn:aws:iam::[0-9]{12}:role/[A-Za-z0-9+=,.@_/-]{4,180}",expected_role_arn) is None:
            raise CandidateActivationSesWorkerError("CANDIDATE_ACTIVATION_WORKER_ROLE_INVALID")
        region=expected_region
        if not isinstance(region,str) or not re.fullmatch(r"[a-z]{2}-[a-z]+-[0-9]",region):
            raise CandidateActivationSesWorkerError("CANDIDATE_ACTIVATION_WORKER_REGION_INVALID")
        account=expected_role_arn.split(":")[4]
        if not queue_url.startswith(f"https://sqs.{region}.amazonaws.com/{account}/"):
            raise CandidateActivationSesWorkerError("CANDIDATE_ACTIVATION_WORKER_QUEUE_SCOPE_MISMATCH")
        if getattr(getattr(ses_client,"meta",None),"region_name",None)!=region:
            raise CandidateActivationSesWorkerError("CANDIDATE_ACTIVATION_WORKER_SES_REGION_MISMATCH")
        if not isinstance(worker_id,str) or not worker_id.strip() or worker_id!=worker_id.strip():
            raise CandidateActivationSesWorkerError("CANDIDATE_ACTIVATION_WORKER_ID_INVALID")
        self.client,self.database,self.sqs,self.sts,self.ses= mongo_client,database,sqs_client,sts_client,ses_client
        self.queue_url,self.role_arn,self.region,self.worker_id=queue_url,expected_role_arn,region,worker_id

    def _verify_role(self)->None:
        try: observed=self.sts.get_caller_identity()
        except Exception as error: raise CandidateActivationSesWorkerError("CANDIDATE_ACTIVATION_WORKER_STS_UNAVAILABLE") from error
        account=self.role_arn.split(":")[4]
        role_name=self.role_arn.split("role/",1)[1].rsplit("/",1)[-1]
        if (not isinstance(observed,Mapping) or observed.get("Account")!=account
            or not isinstance(observed.get("Arn"),str)
            or not observed["Arn"].startswith(f"arn:aws:sts::{account}:assumed-role/{role_name}/")):
            raise CandidateActivationSesWorkerError("CANDIDATE_ACTIVATION_WORKER_ROLE_DENIED")

    def _verify_live_ses_authority(self)->None:
        """Recheck AWS account sending gates and the exact OS identity immediately before SES."""
        try:
            account=self.ses.get_account()
            identity=self.ses.get_email_identity(EmailIdentity="wilsyos.co.za")
        except Exception as error:
            raise CandidateActivationSesWorkerError(
                "CANDIDATE_ACTIVATION_WORKER_SES_AUTHORITY_UNAVAILABLE") from error
        dkim=identity.get("DkimAttributes",{}) if isinstance(identity,Mapping) else {}
        if (not isinstance(account,Mapping)
            or account.get("ProductionAccessEnabled") is not True
            or account.get("SendingEnabled") is not True):
            raise CandidateActivationSesWorkerError(
                "CANDIDATE_ACTIVATION_WORKER_SES_PRODUCTION_SENDING_NOT_ENABLED")
        if (not isinstance(identity,Mapping)
            or identity.get("VerificationStatus")!="SUCCESS"
            or identity.get("VerifiedForSendingStatus") is not True
            or not isinstance(dkim,Mapping) or dkim.get("Status")!="SUCCESS"):
            raise CandidateActivationSesWorkerError(
                "CANDIDATE_ACTIVATION_WORKER_SES_IDENTITY_NOT_VERIFIED")

    def process_one(self,*,now:datetime)->dict[str,Any]:
        self._verify_role()
        if not isinstance(now,datetime) or now.tzinfo is None or now.utcoffset() is None:
            raise CandidateActivationSesWorkerError("CANDIDATE_ACTIVATION_WORKER_CLOCK_INVALID")
        response=self.sqs.receive_message(QueueUrl=self.queue_url,MaxNumberOfMessages=1,
            WaitTimeSeconds=0,MessageSystemAttributeNames=["ApproximateReceiveCount"])
        messages=response.get("Messages",[]) if isinstance(response,Mapping) else []
        if not messages:return {"state":"EMPTY","provider_accepted":False,"recipient_delivered":False}
        message=messages[0]
        if not isinstance(message,Mapping) or not isinstance(message.get("ReceiptHandle"),str):
            raise CandidateActivationSesWorkerError("CANDIDATE_ACTIVATION_WORKER_MESSAGE_INVALID")
        try: body=json.loads(message.get("Body",""))
        except (TypeError,ValueError) as error: raise CandidateActivationSesWorkerError("CANDIDATE_ACTIVATION_WORKER_MESSAGE_INVALID") from error
        if not isinstance(body,dict) or set(body)!={"tenant_id","outbox_id"}:
            raise CandidateActivationSesWorkerError("CANDIDATE_ACTIVATION_WORKER_MESSAGE_SCHEMA_INVALID")
        if body["tenant_id"]!=WILSY_COMPANY_TENANT_ID:
            raise CandidateActivationSesWorkerError("CANDIDATE_ACTIVATION_WORKER_TENANT_DENIED")
        outbox=CandidateActivationDeliveryOutbox(self.database[CandidateActivationDeliveryOutbox.COLLECTION],
            self.database[CandidateActivationDeliveryOutbox.EVENTS])
        try:
            with self.client.start_session() as session:
                claim=session.with_transaction(lambda tx:outbox.decrypt_for_admitted_worker(
                    outbox_id=body["outbox_id"],tenant_id=body["tenant_id"],
                    worker_id=self.worker_id,session=tx),
                    read_concern=ReadConcern("snapshot"),write_concern=WriteConcern(w="majority",j=True),
                    read_preference=ReadPreference.PRIMARY)
        except CandidateActivationOutboxError as error:
            # Duplicate publisher deliveries are harmless once another worker
            # has atomically claimed or completed the same immutable outbox row.
            state=outbox.current.find_one({"tenant_id":body["tenant_id"],
                "outbox_id":body["outbox_id"]},{"_id":0,"state":1})
            if isinstance(state,dict) and state.get("state")!="PENDING_DISPATCH":
                self.sqs.delete_message(QueueUrl=self.queue_url,ReceiptHandle=message["ReceiptHandle"])
                return {"state":"DUPLICATE_SUPPRESSED","provider_accepted":False,
                    "recipient_delivered":False,"candidate_activated":False,"employee_admitted":False}
            raise CandidateActivationSesWorkerError(error.code) from error
        # Source resolver re-reads the exact contact, consent and sender policy;
        # a queue body can never supply an email address or sender identity.
        try:
            with self.client.start_session() as session:
                def resolve_current_authority(tx):
                    authority=CandidateActivationNoticeAuthorityRegistry(
                        self.database[AUTHORIZATION_COLLECTION],
                        self.database[SENDER_POLICY_COLLECTION]).resolve(
                            tenant_id=claim["tenant_id"],candidate_id=claim["candidate_id"],
                            principal_id=claim["principal_id"],profile_reference=claim["profile_reference"],
                            recipient_email=claim["recipient_email"],
                            authorization_id=claim["authorization_id"],
                            authorization_version=claim["authorization_version"],
                            sender_policy_id=claim["sender_policy_id"],
                            sender_policy_version=claim["sender_policy_version"],
                            now=now,session=tx)
                    if (claim.get("recipient_email_sha3_512")!=authority.recipient_email_sha3_512
                        or claim.get("contact_source_reference")!=authority.contact_source_reference):
                        raise CandidateActivationNoticeAuthorityError(
                            "CANDIDATE_ACTIVATION_NOTICE_CURRENT_CONTACT_SOURCE_MISMATCH")
                    expires_at=datetime.fromisoformat(claim["expires_at"])
                    activation_url=("https://"+authority.activation_hostname+
                        "/candidate-activation/complete?"+urlencode({"token":claim["challenge_token"]}))
                    return VerifiedCandidateActivationNoticeSource(
                        tenant_id=claim["tenant_id"],candidate_id=claim["candidate_id"],
                        principal_id=claim["principal_id"],outbox_id=claim["outbox_id"],
                        recipient_email=claim["recipient_email"],contact_source_verified=True,
                        notice_authorization_reference=authority.authorization_id,
                        sender_email=authority.sender_email,
                        sender_policy_reference=authority.sender_policy_id,
                        configuration_set=authority.configuration_set,
                        activation_url=activation_url,activation_hostname=authority.activation_hostname,
                        activation_token=claim["challenge_token"],expires_at=expires_at)
                source=session.with_transaction(resolve_current_authority,
                    read_concern=ReadConcern("snapshot"),write_concern=WriteConcern(w="majority",j=True),
                    read_preference=ReadPreference.PRIMARY)
        except Exception as error:
            # Current authorization or sender-policy failure occurs before the
            # SES adapter is called; never downgrade it to an unverified send.
            raise CandidateActivationSesWorkerError(
                getattr(error,"code","CANDIDATE_ACTIVATION_WORKER_PROTECTED_SOURCE_DENIED")) from error
        self._verify_live_ses_authority()
        try:
            accepted=submit_candidate_activation_notice_to_ses(
                claim=claim,source=source,ses_client=self.ses,
                configured_region=self.region,now=now)
        except CandidateActivationSesDispatchError as error:
            # Outcome uncertainty must not release the lease or retry the SES
            # side effect blindly. SQS remains unacknowledged for reconciliation.
            raise CandidateActivationSesWorkerError(error.code) from error
        with self.client.start_session() as session:
            session.with_transaction(lambda tx:outbox.mark_provider_accepted(
                outbox_id=accepted["outbox_id"],tenant_id=accepted["tenant_id"],
                worker_id=self.worker_id,provider_message_id=accepted["provider_message_id"],
                sender_sha3_512=accepted["sender_sha3_512"],
                recipient_sha3_512=accepted["recipient_sha3_512"],
                configuration_set=accepted["configuration_set"],aws_region=accepted["aws_region"],
                session=tx),
                read_concern=ReadConcern("snapshot"),write_concern=WriteConcern(w="majority",j=True),
                read_preference=ReadPreference.PRIMARY)
        self.sqs.delete_message(QueueUrl=self.queue_url,ReceiptHandle=message["ReceiptHandle"])
        return {"state":"PROVIDER_ACCEPTED_NOT_DELIVERED","tenant_id":accepted["tenant_id"],
            "candidate_id":accepted["candidate_id"],"outbox_id":accepted["outbox_id"],
            "provider_message_id":accepted["provider_message_id"],
            "provider_accepted":True,"recipient_delivered":False,
            "candidate_activated":False,"employee_admitted":False}

__all__=["CandidateActivationSesWorkerError","CandidateActivationSesDispatchWorker"]
# ARTIFACT: tools/eos/saas/hr/candidate_activation_ses_worker.py
# VERSION: v1.0.3-CANDIDATE-ACTIVATION-SES-WORKER
# AUTHORITY BOUNDARY: Dedicated worker transport only; no candidate, employee or delivery authority.
# TENANT POSTURE: Exact canonical WILSY tenant and immutable outbox.
# FAIL-CLOSED POSTURE: Missing IAM, contact consent, sender policy, KMS or source evidence denies.
# FINANCIAL AUTHORITY BOUNDARY: None; Kennel EOS remains exclusive.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
