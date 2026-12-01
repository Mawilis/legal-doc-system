"""TITLE: WILSY EOS protected interview notice SES dispatch worker.
VERSION: v1.0.0-HR19-SINGLE-SEND-VERIFIED-SOURCE
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Dispatch one current consented interview notice through a dedicated
    AWS SES worker role, with single-use outbox claim and provider receipts.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/interview_invitation_ses_worker.py
COLLABORATION / OWNERSHIP: Dedicated worker scheduler and IAM role; canonical
    candidate/profile/consent/interview/invitation registries.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.0.0-HR19-SINGLE-SEND-VERIFIED-SOURCE enforces independent STS
    role, exact source fingerprint, enrolled candidate contact consent,
    KMS-protected recipient, approved sender/origin and one SES call with
    no automatic retry of ambiguous outcomes.
COMPLIANCE: AGENTS.md; POPIA sections 11, 13, 19; GDPR Article 32; AWS SES.
SECURITY / PRIVACY POSTURE: Recipient address never stored in outbox or logs.
    No applicant identity documents, compensation or meeting secrets in email.
TENANT BOUNDARY: Every source/receipt scoped to exact tenant and interview revision.
AUTHORITY BOUNDARY: Not HTTP callable. Worker IAM and preprovisioned sender
    policy independently admitted; provider SDK acceptance is not delivery.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively; no offer commitment.
TRANSACTION BOUNDARY: Source/claim/receipt use separate majority Mongo transactions;
    SES is called only outside transaction and never automatically retried.
"""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha3_512
import json
import re
from typing import Any, Mapping
from urllib.parse import urlsplit

from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.saas.domain.hiring_lifecycle import CandidateStage
from tools.eos.saas.hr.hiring_lifecycle_registry import (
    HiringLifecycleRegistry, CANDIDATE_COLLECTION, OFFER_COLLECTION, EVENT_COLLECTION,
)
from tools.eos.saas.hr.interview_session_registry import (
    InterviewSessionRegistry, COLLECTION as SESSION_COLLECTION,
    EVENT_COLLECTION as SESSION_EVENTS,
)
from tools.eos.saas.hr.interview_invitation_outbox import (
    InterviewInvitationOutbox, COLLECTION as INVITATIONS,
    EVENT_COLLECTION as INVITATION_EVENTS,
)
from tools.eos.saas.hr.interview_contact_consent_registry import (
    InterviewContactConsentRegistry, COLLECTION as CONSENTS,
    EVENT_COLLECTION as CONSENT_EVENTS,
)
from tools.eos.saas.hr.protected_applicant_profile_registry import (
    ProtectedApplicantProfileRegistry, PROFILE_COLLECTION,
    PROFILE_EVENT_COLLECTION,
)
from tools.eos.saas.hr.offer_candidate_session_admission import CandidatePortalSessionAdmission

VERSION = "v1.0.0-HR19-SINGLE-SEND-VERIFIED-SOURCE"
_EMAIL = re.compile(r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,63}$")
_ROLE = re.compile(r"^arn:aws:iam::[0-9]{12}:role/[A-Za-z0-9+=,.@_/-]{4,180}$")


class InterviewDispatchWorkerError(RuntimeError):
    """Non-personal-data source, IAM, provider or receipt outcome classification."""

    def __init__(self, code: str) -> None:
        """Retain a safe structured code without SMTP or candidate data."""
        self.code = code
        super().__init__(code)


class InterviewInvitationSesWorker:
    """One-send worker with explicit independently approved sender policy.

    This service is inert until separately deployed with a dedicated STS role,
    real SES sender verification, working candidate portal and protected KMS.
    It never grants or creates any of those external capabilities.
    """

    def __init__(
        self, *, mongo_client: Any, database: Any,
        kms_client: Any, kms_key_id: str,
        sts_client: Any, ses_client: Any, region: str,
        expected_role_arn: str, tenant_sender_policies: Mapping[str, Mapping[str, object]],
    ) -> None:
        """Bind role-isolated providers and preprovisioned approved tenant sender policies."""
        if any(value is None for value in (
            mongo_client, database, kms_client, sts_client, ses_client,
        )):
            raise InterviewDispatchWorkerError("INTERVIEW_WORKER_SOURCE_UNAVAILABLE")
        if (not isinstance(kms_key_id, str) or not kms_key_id
            or not isinstance(region, str)
            or not re.fullmatch(r"[a-z]{2}-[a-z]+-[0-9]", region)
            or not isinstance(expected_role_arn, str)
            or _ROLE.fullmatch(expected_role_arn) is None
            or not isinstance(tenant_sender_policies, Mapping)):
            raise InterviewDispatchWorkerError("INTERVIEW_WORKER_CONFIGURATION_INVALID")
        self.client = mongo_client
        self.db = database
        self.kms = kms_client
        self.kms_key_id = kms_key_id
        self.sts = sts_client
        self.ses = ses_client
        self.region = region
        self.role_arn = expected_role_arn
        self.policies = tenant_sender_policies

    def _verify_worker_role(self) -> str:
        """Require exact assumed AWS IAM worker role and expected SES region."""
        try:
            identity = self.sts.get_caller_identity()
        except Exception as error:
            raise InterviewDispatchWorkerError("INTERVIEW_WORKER_STS_UNAVAILABLE") from error
        account = self.role_arn.split(":")[4]
        role_name = self.role_arn.split("role/",1)[1].split("/")[-1]
        arn = identity.get("Arn") if isinstance(identity,dict) else None
        if (not isinstance(identity,dict) or identity.get("Account") != account
            or not isinstance(arn,str)
            or not arn.startswith(f"arn:aws:sts::{account}:assumed-role/{role_name}/")
            or getattr(getattr(self.ses,"meta",None),"region_name",None) != self.region):
            raise InterviewDispatchWorkerError("INTERVIEW_WORKER_IAM_REGION_DENIED")
        return arn

    def _policy(self, tenant: str) -> dict[str, str]:
        """Validate deployment-approved sender, portal and live-provider readiness."""
        value = self.policies.get(tenant)
        if not isinstance(value,Mapping) or value.get("status") != "LIVE_VERIFIED":
            raise InterviewDispatchWorkerError("INTERVIEW_TENANT_SENDER_NOT_APPROVED")
        sender = value.get("sender_email")
        portal = value.get("candidate_portal_url")
        config = value.get("configuration_set")
        if (not isinstance(sender,str) or _EMAIL.fullmatch(sender) is None
            or not isinstance(portal,str) or len(portal)>2048
            or not isinstance(config,str)
            or re.fullmatch(r"[A-Za-z0-9_-]{1,64}",config) is None):
            raise InterviewDispatchWorkerError("INTERVIEW_TENANT_SENDER_INVALID")
        parsed = urlsplit(portal)
        if (parsed.scheme != "https" or not parsed.hostname
            or parsed.port not in (None,443)
            or parsed.username or parsed.password or parsed.fragment
            or not parsed.path.startswith("/candidate-portal/interviews")):
            raise InterviewDispatchWorkerError("INTERVIEW_TENANT_PORTAL_NOT_VERIFIED")
        return {"sender":sender,"portal":portal,"config":config}

    def _tx(self, callback):
        """Run exactly one source snapshot with majority journaled commitment."""
        with self.client.start_session() as session:
            return session.with_transaction(
                callback,
                read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority",j=True),
                read_preference=ReadPreference.PRIMARY,
            )

    def _source(self, *, tenant: str, invitation_id: str, session: object) -> dict[str, object]:
        """Verify all consent, active source and protected contact before SES call."""
        outbox = InterviewInvitationOutbox(self.db[INVITATIONS],self.db[INVITATION_EVENTS])
        invite = outbox.get(tenant_id=tenant,invitation_id=invitation_id,session=session)
        if invite["status"] not in ("QUEUED","IN_FLIGHT"):
            raise InterviewDispatchWorkerError("INTERVIEW_INVITATION_NOT_DISPATCHABLE")
        interview = InterviewSessionRegistry(
            self.db[SESSION_COLLECTION],self.db[SESSION_EVENTS],
        ).get(tenant_id=tenant,interview_id=invite["interview_id"],session=session)
        if (interview["candidate_id"] != invite["candidate_id"]
            or interview["revision"] != invite["interview_revision"]
            or interview["status"] != "SCHEDULED"):
            raise InterviewDispatchWorkerError("INTERVIEW_DISPATCH_SOURCE_STALE")
        candidate = HiringLifecycleRegistry(
            self.db[CANDIDATE_COLLECTION],self.db[OFFER_COLLECTION],
            self.db[EVENT_COLLECTION],
        ).get_candidate(
            tenant_id=tenant,candidate_id=invite["candidate_id"],session=session,
        )
        if (candidate.stage is not CandidateStage.INTERVIEW
            or candidate.revision != interview["candidate_revision"]
            or candidate.requisition_id != interview["requisition_id"]):
            raise InterviewDispatchWorkerError("INTERVIEW_DISPATCH_CANDIDATE_STALE")
        consent = InterviewContactConsentRegistry(
            self.db[CONSENTS],self.db[CONSENT_EVENTS],
        ).get(tenant_id=tenant,candidate_id=invite["candidate_id"],session=session)
        if consent is None or consent["status"] != "OPTED_IN":
            raise InterviewDispatchWorkerError("INTERVIEW_DISPATCH_CONSENT_REQUIRED")
        now = datetime.now(timezone.utc)
        enrollment = self.db[CandidatePortalSessionAdmission.COLLECTION].find_one({
            "tenant_id":tenant,"candidate_id":invite["candidate_id"],
            "principal_id":consent["principal_id"],"role":"CANDIDATE",
            "state":"ACTIVE","revoked_at":None,"approval_state":"APPROVED",
            "subject_binding_sha3_512":consent["source_subject_sha3_512"],
            "valid_from":{"$lte":now},"valid_until":{"$gt":now},
        },session=session)
        if (not isinstance(enrollment,dict)
            or enrollment.get("approved_by_principal_id")
            in (None,enrollment.get("enrolled_by_principal_id"),consent["principal_id"])
            or enrollment.get("enrolled_by_principal_id") == consent["principal_id"]):
            raise InterviewDispatchWorkerError("INTERVIEW_DISPATCH_ENROLLMENT_INVALID")
        source={
            "tenant_id":tenant,"candidate_id":invite["candidate_id"],
            "interview_id":invite["interview_id"],
            "interview_revision":interview["revision"],
            "booking":interview["booking"],
            "consent_reference":consent["consent_reference"],
            "consent_revision":consent["revision"],
            "candidate_profile_reference":candidate.candidate_profile_reference,
            "subject_binding":consent["source_subject_sha3_512"],
        }
        digest=sha3_512(json.dumps(
            source,sort_keys=True,separators=(",",":"),
        ).encode()).hexdigest()
        if digest != invite["source_fingerprint"]:
            raise InterviewDispatchWorkerError("INTERVIEW_DISPATCH_SOURCE_DRIFT")
        protected=ProtectedApplicantProfileRegistry(
            self.db[PROFILE_COLLECTION],self.db[PROFILE_EVENT_COLLECTION],
            kms_client=self.kms,kms_key_id=self.kms_key_id,
        ).read_profile(
            tenant_id=tenant,
            profile_reference=candidate.candidate_profile_reference,
            session=session,
        )
        recipient=protected.get("contact_email")
        if not isinstance(recipient,str) or _EMAIL.fullmatch(recipient) is None:
            raise InterviewDispatchWorkerError("INTERVIEW_DISPATCH_RECIPIENT_INVALID")
        return {"recipient":recipient,"invitation":invite,
                "interview":interview,"consent":consent}

    def process_one(self, *, tenant_id: str, invitation_id: str) -> dict[str, object]:
        """Send once after dedicated STS admission, exact consent and unique claim.

        Any uncertainty after the provider call is classified for reconciliation
        and MUST NEVER be automatically retried; a provider-accepted response
        is not recipient delivery or candidate confirmation.
        """
        worker=self._verify_worker_role()
        if not isinstance(tenant_id,str) or not tenant_id or tenant_id!=tenant_id.strip():
            raise InterviewDispatchWorkerError("INTERVIEW_DISPATCH_TENANT_INVALID")
        policy=self._policy(tenant_id)
        try:
            self._tx(lambda tx:self._source(
                tenant=tenant_id,invitation_id=invitation_id,session=tx,
            ))
        except Exception as error:
            raise InterviewDispatchWorkerError("INTERVIEW_DISPATCH_SOURCE_UNVERIFIED") from error
        try:
            claim=self._tx(lambda tx:InterviewInvitationOutbox(
                self.db[INVITATIONS],self.db[INVITATION_EVENTS],
            ).claim_for_delivery(
                tenant_id=tenant_id,invitation_id=invitation_id,
                verified_worker_reference=worker,session=tx,
            ))
        except Exception as error:
            raise InterviewDispatchWorkerError("INTERVIEW_DISPATCH_CLAIM_FAILED") from error
        if claim is None:
            return {"tenant_id":tenant_id,"invitation_id":invitation_id,
                    "status":"NOT_QUEUED_OR_ALREADY_CLAIMED",
                    "provider_accepted":False,"recipient_delivered":False}
        try:
            source=self._tx(lambda tx:self._source(
                tenant=tenant_id,invitation_id=invitation_id,session=tx,
            ))
        except Exception as error:
            self._mark_uncertain(tenant_id,invitation_id,claim,worker)
            raise InterviewDispatchWorkerError("INTERVIEW_DISPATCH_SOURCE_CHANGED") from error
        try:
            result=self.ses.send_email(
                FromEmailAddress=policy["sender"],
                Destination={"ToAddresses":[source["recipient"]]},
                Content={"Simple":{
                    "Subject":{"Data":"Your interview is ready for secure review","Charset":"UTF-8"},
                    "Body":{"Text":{"Data":
                        "An interview appointment is ready in WILSY OS. "
                        "Sign in to your authenticated candidate portal to review it: "
                        +policy["portal"],"Charset":"UTF-8"}},
                }},
                ConfigurationSetName=policy["config"],
                EmailTags=[{"Name":"interview-correlation",
                    "Value":sha3_512((tenant_id+"|"+invitation_id).encode()).hexdigest()[:32]}],
            )
        except Exception as error:
            self._mark_uncertain(tenant_id,invitation_id,claim,worker)
            raise InterviewDispatchWorkerError("INTERVIEW_SES_OUTCOME_UNCERTAIN") from error
        provider_id=result.get("MessageId") if isinstance(result,dict) else None
        if not isinstance(provider_id,str) or not 4<=len(provider_id)<=255:
            self._mark_uncertain(tenant_id,invitation_id,claim,worker)
            raise InterviewDispatchWorkerError("INTERVIEW_SES_RECEIPT_UNVERIFIED")
        try:
            receipt=self._tx(lambda tx:InterviewInvitationOutbox(
                self.db[INVITATIONS],self.db[INVITATION_EVENTS],
            ).record_receipt(
                tenant_id=tenant_id,invitation_id=invitation_id,
                expected_revision=claim["revision"],
                target_status="PROVIDER_ACCEPTED",
                verified_source="VERIFIED_PROVIDER",
                verified_actor_reference=worker,
                receipt_reference=provider_id,
                idempotency_key="ses-provider-"+invitation_id,
                session=tx,
            ))
        except Exception as error:
            raise InterviewDispatchWorkerError("INTERVIEW_SES_ACCEPTED_PERSISTENCE_UNCERTAIN") from error
        return {"tenant_id":tenant_id,"invitation_id":invitation_id,
                "status":receipt["status"],"provider_accepted":True,
                "recipient_delivered":False,"candidate_confirmed":False}

    def _mark_uncertain(self, tenant: str, invitation: str,
                        claim: Mapping[str,object], worker: str) -> None:
        """Quarantine ambiguous provider effects; never admit automatic resend."""
        try:
            self._tx(lambda tx:InterviewInvitationOutbox(
                self.db[INVITATIONS],self.db[INVITATION_EVENTS],
            ).record_receipt(
                tenant_id=tenant,invitation_id=invitation,
                expected_revision=claim["revision"],
                target_status="RECONCILIATION_REQUIRED",
                verified_source="VERIFIED_WORKER",
                verified_actor_reference=worker,
                receipt_reference="ambiguous-"+invitation,
                idempotency_key="quarantine-"+invitation,
                session=tx,
            ))
        except Exception as error:
            raise InterviewDispatchWorkerError("INTERVIEW_SES_QUARANTINE_UNAVAILABLE") from error


# ARTIFACT: tools/eos/saas/hr/interview_invitation_ses_worker.py
# VERSION: v1.0.0-HR19-SINGLE-SEND-VERIFIED-SOURCE
# AUTHORITY BOUNDARY: Separate approved STS worker, exact KMS source and sender.
# TENANT POSTURE: Exact source, consent, revision, sender and receipt.
# FAIL-CLOSED POSTURE: Uncertain SES outcomes require manual reconciliation.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
