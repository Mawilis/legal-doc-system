"""TITLE: WILSY EOS candidate activation AWS SES dispatch adapter.
VERSION: v1.1.0-PRIVATE-ACTIVATION-LINK
CHANGELOG: v1.1.0-PRIVATE-ACTIVATION-LINK Binds the exact subject path and confines the one-use secret to the URL fragment.
AUTHORITY: Provider transport only; no identity, activation or delivery authority.
EPITOME: Send an activation notice only from independently verified contact, consent, sender and KMS-released challenge sources.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/candidate_activation_ses_dispatch_adapter.py
CERTIFICATION / UPDATE DATE: 2026-12-15.
CHANGELOG: Adds source-bound SES activation notice transport with explicit provider-accepted-not-delivered result.
COLLABORATION / OWNERSHIP: EOS candidate IAM, enrollment and notification services.
COMPLIANCE: POPIA section 19; GDPR Article 32; AWS SES.
SECURITY / PRIVACY POSTURE: HTTPS-only activation URL; no challenge or recipient persistence in this adapter.
TENANT BOUNDARY: Exact tenant/candidate/principal/outbox binding.
AUTHORITY BOUNDARY: Caller verifies candidate contact, consent, sender and worker IAM; adapter only sends.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha3_256, sha3_512
from typing import Any
from urllib.parse import urlsplit, parse_qs, quote
import re

class CandidateActivationSesDispatchError(RuntimeError):
    """Bounded sender authorization, source or transport rejection."""
    def __init__(self,code:str):
        self.code=code
        super().__init__(code)

@dataclass(frozen=True,slots=True)
class VerifiedCandidateActivationNoticeSource:
    """Worker-supplied verified recipient, independent contact consent and sender policy evidence."""
    tenant_id:str
    candidate_id:str
    principal_id:str
    outbox_id:str
    recipient_email:str
    contact_verified:bool
    contact_consent_reference:str
    sender_email:str
    sender_policy_reference:str
    configuration_set:str
    activation_url:str
    activation_hostname:str
    activation_token:str
    expires_at:datetime

def _text(v:Any,label:str,max_len:int=240)->str:
    if not isinstance(v,str) or not 1<=len(v.strip())<=max_len or v!=v.strip():
        raise CandidateActivationSesDispatchError(f"CANDIDATE_ACTIVATION_SES_{label}_INVALID")
    return v

def _email(v:Any,label:str)->str:
    value=_text(v,label,254)
    if re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+",value) is None:
        raise CandidateActivationSesDispatchError(f"CANDIDATE_ACTIVATION_SES_{label}_INVALID")
    return value

def submit_candidate_activation_notice_to_ses(*, claim:dict[str,Any],
    source:VerifiedCandidateActivationNoticeSource, ses_client:Any,
    configured_region:str, now:datetime)->dict[str,Any]:
    """Call SES only after caller's exact protected source resolution."""
    if not isinstance(claim,dict) or not isinstance(source,VerifiedCandidateActivationNoticeSource):
        raise CandidateActivationSesDispatchError("CANDIDATE_ACTIVATION_SES_VERIFIED_SOURCE_REQUIRED")
    if not isinstance(now,datetime) or now.tzinfo is None or now.utcoffset() is None:
        raise CandidateActivationSesDispatchError("CANDIDATE_ACTIVATION_SES_CLOCK_INVALID")
    now=now.astimezone(timezone.utc)
    region=_text(configured_region,"REGION",50)
    if ses_client is None or getattr(getattr(ses_client,"meta",None),"region_name",None)!=region:
        raise CandidateActivationSesDispatchError("CANDIDATE_ACTIVATION_SES_REGION_CLIENT_REQUIRED")
    for name,value in (("TENANT",source.tenant_id),("CANDIDATE",source.candidate_id),
                       ("PRINCIPAL",source.principal_id),("OUTBOX",source.outbox_id)):
        _text(value,name,180)
    if (claim.get("tenant_id")!=source.tenant_id or claim.get("candidate_id")!=source.candidate_id
        or claim.get("principal_id")!=source.principal_id or claim.get("outbox_id")!=source.outbox_id
        or claim.get("state")!="IN_FLIGHT"):
        raise CandidateActivationSesDispatchError("CANDIDATE_ACTIVATION_SES_OUTBOX_SOURCE_MISMATCH")
    if source.contact_verified is not True or not source.contact_consent_reference:
        raise CandidateActivationSesDispatchError("CANDIDATE_ACTIVATION_SES_CONTACT_CONSENT_REQUIRED")
    sender=_email(source.sender_email,"SENDER_EMAIL")
    recipient=_email(source.recipient_email,"RECIPIENT_EMAIL")
    _text(source.contact_consent_reference,"CONTACT_CONSENT")
    _text(source.sender_policy_reference,"SENDER_POLICY")
    config=_text(source.configuration_set,"CONFIGURATION_SET",64)
    if re.fullmatch(r"[A-Za-z0-9_-]+",config) is None:
        raise CandidateActivationSesDispatchError("CANDIDATE_ACTIVATION_SES_CONFIGURATION_SET_INVALID")
    expires=source.expires_at
    if not isinstance(expires,datetime) or expires.tzinfo is None or expires.utcoffset() is None or expires<=now:
        raise CandidateActivationSesDispatchError("CANDIDATE_ACTIVATION_SES_CHALLENGE_EXPIRED")
    token=_text(source.activation_token,"ACTIVATION_TOKEN",512)
    url=urlsplit(_text(source.activation_url,"ACTIVATION_URL",2048))
    host=_text(source.activation_hostname,"ACTIVATION_HOST",255).lower()
    try: port=url.port
    except ValueError as error: raise CandidateActivationSesDispatchError("CANDIDATE_ACTIVATION_SES_URL_INVALID") from error
    if (url.scheme!="https" or url.hostname!=host or port not in (None,443)
        or url.username or url.password or url.query or url.path!="/candidate-activation/"+quote(source.candidate_id,safe="")):
        raise CandidateActivationSesDispatchError("CANDIDATE_ACTIVATION_SES_URL_INVALID")
    try:
        query=parse_qs(url.fragment,strict_parsing=True)
    except ValueError as error:
        raise CandidateActivationSesDispatchError("CANDIDATE_ACTIVATION_SES_URL_INVALID") from error
    if set(query)!={"token"} or len(query["token"])!=1 or query["token"][0]!=token:
        raise CandidateActivationSesDispatchError("CANDIDATE_ACTIVATION_SES_TOKEN_URL_MISMATCH")
    correlation=sha3_256((source.tenant_id+"|"+source.candidate_id+"|"+source.outbox_id).encode()).hexdigest()[:32]
    email={
        "FromEmailAddress":sender,"Destination":{"ToAddresses":[recipient]},
        "Content":{"Simple":{
            "Subject":{"Data":"Activate your WILSY candidate account","Charset":"UTF-8"},
            "Body":{"Text":{"Data":
                "Your candidate account is ready for activation. Complete activation before the link expires.\n\n"
                "Activate securely: "+source.activation_url+"\n\n"
                "Activation does not constitute an employment offer acceptance or employee admission.\n",
                "Charset":"UTF-8"}}}},
        "ConfigurationSetName":config,
        "EmailTags":[{"Name":"candidate-activation-correlation","Value":correlation}],
    }
    try: result=ses_client.send_email(**email)
    except Exception as error:
        raise CandidateActivationSesDispatchError("CANDIDATE_ACTIVATION_SES_OUTCOME_UNCERTAIN") from error
    message_id=result.get("MessageId") if isinstance(result,dict) else None
    if not isinstance(message_id,str) or not 4<=len(message_id)<=255:
        raise CandidateActivationSesDispatchError("CANDIDATE_ACTIVATION_SES_OUTCOME_UNCERTAIN")
    return {"tenant_id":source.tenant_id,"candidate_id":source.candidate_id,
        "principal_id":source.principal_id,"outbox_id":source.outbox_id,
        "provider":"AWS_SES","provider_message_id":message_id,
        "provider_accepted":True,"recipient_delivered":False,
        "candidate_activated":False,"employee_admitted":False,
        "correlation_id":correlation,"activation_token_sha3_512":sha3_512(token.encode()).hexdigest()}

__all__=["CandidateActivationSesDispatchError","VerifiedCandidateActivationNoticeSource",
         "submit_candidate_activation_notice_to_ses"]
# ARTIFACT: tools/eos/saas/hr/candidate_activation_ses_dispatch_adapter.py
# VERSION: v1.1.0-PRIVATE-ACTIVATION-LINK
# AUTHORITY BOUNDARY: AWS SES transport only; no activation or delivery claim.
# TENANT POSTURE: Exact candidate and outbox scope.
# FAIL-CLOSED POSTURE: Unverified contact, consent, sender, URL or source denies.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
