"""TITLE: WILSY EOS privacy-preserving SES employment-offer notice adapter.
VERSION: v1.0.1-STRICT-SECURE-PORTAL-URL
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Submit one source-bound, consent-verified secure-portal offer notice to SES without claiming recipient delivery.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/offer_ses_dispatch_adapter.py
COLLABORATION / OWNERSHIP: Independently authorized HR delivery worker, canonical outbox, protected profile, signed document custody and verified candidate portal.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.0.1-STRICT-SECURE-PORTAL-URL rejects malformed secure portal ports with a bounded domain error before SES call.\nHISTORICAL CHANGELOG: v1.0.0-SES-SOURCE-BOUND-OFFER-NOTICE prevents compensation and offer PDF leaking into email, validates a verified same-tenant outbox claim and a secure invitation token, and returns only a provider-acceptance receipt.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; AWS SES message-event semantics.
SECURITY / PRIVACY POSTURE: No employment terms or candidate identity documents sent by email; portal must be live and protected; no automatic retry after ambiguous provider outcome.
TENANT BOUNDARY: Verified contact, candidate, offer, document and dispatch intent must match the exact tenant.
AUTHORITY BOUNDARY: Caller owns separately authorized worker IAM, approved tenant sender policy and portal-token/signature verification before constructing source; this adapter does not grant authority.
FINANCIAL AUTHORITY BOUNDARY: No payroll or payment.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from hashlib import sha3_256, sha3_512
import re
from typing import Any, Mapping
from urllib.parse import parse_qs, urlsplit


class OfferSesDispatchError(RuntimeError):
    """Source, identity, contact, configuration or ambiguous provider outcome rejected."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


def _text(value: object, name: str, length: int = 240) -> str:
    if not isinstance(value, str) or not 1 <= len(value) <= length or value.strip() != value:
        raise OfferSesDispatchError("OFFER_SES_" + name + "_INVALID")
    if any(ord(char) < 32 or ord(char) == 127 for char in value):
        raise OfferSesDispatchError("OFFER_SES_" + name + "_INVALID")
    return value


def _digest(value: object, name: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{128}", value):
        raise OfferSesDispatchError("OFFER_SES_" + name + "_INVALID")
    return value


def _email(value: object, name: str) -> str:
    value = _text(value, name, 254)
    if not re.fullmatch(r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,63}", value):
        raise OfferSesDispatchError("OFFER_SES_" + name + "_INVALID")
    if ".." in value or value.startswith(".") or ".." in value.rsplit("@", 1)[1]:
        raise OfferSesDispatchError("OFFER_SES_" + name + "_INVALID")
    return value


def _clock(value: object, name: str) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise OfferSesDispatchError("OFFER_SES_" + name + "_INVALID")
    return value.astimezone(timezone.utc)


@dataclass(frozen=True, slots=True)
class VerifiedOfferNoticeSource:
    """Source-bound inputs from protected EOS registries, never browser-submitted."""

    tenant_id: str
    offer_id: str
    candidate_id: str
    source_revision: int
    source_fingerprint: str
    candidate_profile_reference: str
    protected_contact_reference: str
    recipient_email: str
    candidate_contact_consent_reference: str
    contact_verified_at: datetime
    signed_offer_custody_reference: str
    signed_offer_pdf_sha3_512: str
    secure_portal_url: str
    secure_portal_hostname: str
    portal_token_sha3_512: str
    portal_expires_at: datetime
    portal_operational_status: str
    approved_sender_email: str
    sender_policy_reference: str
    configuration_set: str


def submit_offer_notice_to_ses(
    *, claim: Mapping[str, Any], source: VerifiedOfferNoticeSource,
    ses_client: Any, configured_region: str, now: datetime,
) -> dict[str, Any]:
    """Submit one message to SES; provider acceptance is never delivery.

    The authorized worker must independently load source records and verify
    invitation issuer signature, candidate contact consent, signed-document
    custody/version, tenant sender IAM and current portal availability. The
    adapter checks exact source matching and transport safety. Unexpected SES
    errors have ambiguous side effects and MUST be reconciled, not resent.
    """
    if not isinstance(claim, Mapping) or not isinstance(source, VerifiedOfferNoticeSource):
        raise OfferSesDispatchError("OFFER_SES_VERIFIED_SOURCE_REQUIRED")
    now = _clock(now, "CLOCK")
    configured_region = _text(configured_region, "REGION", 50)
    if ses_client is None or getattr(getattr(ses_client, "meta", None), "region_name", None) != configured_region:
        raise OfferSesDispatchError("OFFER_SES_DEDICATED_REGION_CLIENT_REQUIRED")
    tenant_id = _text(source.tenant_id, "TENANT")
    offer_id = _text(source.offer_id, "OFFER")
    candidate_id = _text(source.candidate_id, "CANDIDATE")
    _digest(source.source_fingerprint, "OFFER_DIGEST")
    _digest(source.signed_offer_pdf_sha3_512, "SIGNED_DOCUMENT_DIGEST")
    _digest(source.portal_token_sha3_512, "PORTAL_TOKEN_DIGEST")
    _text(source.candidate_profile_reference, "CANDIDATE_PROFILE")
    _text(source.protected_contact_reference, "PROTECTED_CONTACT")
    _text(source.candidate_contact_consent_reference, "CONTACT_CONSENT")
    _text(source.signed_offer_custody_reference, "SIGNED_DOCUMENT_CUSTODY")
    _text(source.sender_policy_reference, "SENDER_POLICY")
    sender = _email(source.approved_sender_email, "SENDER_EMAIL")
    recipient = _email(source.recipient_email, "RECIPIENT_EMAIL")
    if (claim.get("tenant_id") != tenant_id or claim.get("offer_id") != offer_id
        or claim.get("candidate_id") != candidate_id or claim.get("state") != "IN_FLIGHT"
        or claim.get("source_revision") != source.source_revision
        or claim.get("source_fingerprint") != source.source_fingerprint):
        raise OfferSesDispatchError("OFFER_SES_OUTBOX_SOURCE_MISMATCH")
    if type(source.source_revision) is not int or source.source_revision < 1:
        raise OfferSesDispatchError("OFFER_SES_OFFER_REVISION_INVALID")
    if _clock(claim.get("lease_expires_at"), "LEASE_EXPIRY") <= now:
        raise OfferSesDispatchError("OFFER_SES_LEASE_EXPIRED")
    verified = _clock(source.contact_verified_at, "CONTACT_VERIFIED_AT")
    expires = _clock(source.portal_expires_at, "PORTAL_EXPIRES_AT")
    if not verified <= now or expires <= now or expires > now + timedelta(days=30):
        raise OfferSesDispatchError("OFFER_SES_SOURCE_OR_INVITATION_EXPIRED")
    if source.portal_operational_status != "LIVE_VERIFIED":
        raise OfferSesDispatchError("OFFER_SES_PORTAL_NOT_VERIFIED")
    url = urlsplit(_text(source.secure_portal_url, "PORTAL_URL", 2048))
    expected_host = _text(source.secure_portal_hostname, "PORTAL_HOST", 255).lower()
    try:
        supplied_port = url.port
    except ValueError as exc:
        raise OfferSesDispatchError("OFFER_SES_PORTAL_ORIGIN_INVALID") from exc
    if (url.scheme != "https" or url.hostname != expected_host or
        supplied_port not in (None, 443) or url.username or url.password or url.fragment or
        not url.path.startswith("/offers/")):
        raise OfferSesDispatchError("OFFER_SES_PORTAL_ORIGIN_INVALID")
    tokens = parse_qs(url.query, strict_parsing=True)
    if set(tokens) != {"token"} or len(tokens["token"]) != 1:
        raise OfferSesDispatchError("OFFER_SES_PORTAL_TOKEN_MISSING")
    token = tokens["token"][0]
    if len(token) < 24 or len(token) > 512 or sha3_512(token.encode()).hexdigest() != source.portal_token_sha3_512:
        raise OfferSesDispatchError("OFFER_SES_PORTAL_TOKEN_SOURCE_MISMATCH")
    config_set = _text(source.configuration_set, "CONFIGURATION_SET", 64)
    if not re.fullmatch(r"[A-Za-z0-9_-]+", config_set):
        raise OfferSesDispatchError("OFFER_SES_CONFIGURATION_SET_INVALID")
    correlation = sha3_256((tenant_id+"|"+offer_id+"|"+str(source.source_revision)).encode()).hexdigest()[:32]
    email = {
        "FromEmailAddress": sender,
        "Destination": {"ToAddresses": [recipient]},
        "Content": {"Simple": {
            "Subject": {"Data": "Your employment offer is ready for secure review", "Charset": "UTF-8"},
            "Body": {"Text": {"Data":
                "An employment offer is available in your secure candidate portal.\n"
                "Please review the terms and respond before the invitation expires.\n\n"
                "Secure offer: " + source.secure_portal_url + "\n\n"
                "This notice is not evidence of employment, signature or acceptance.\n",
                "Charset": "UTF-8"}},
        }},
        "ConfigurationSetName": config_set,
        "EmailTags": [{"Name": "offer-correlation", "Value": correlation}],
    }
    try:
        result = ses_client.send_email(**email)
    except Exception as exc:
        raise OfferSesDispatchError("OFFER_SES_PROVIDER_OUTCOME_UNCERTAIN") from exc
    message_id = result.get("MessageId") if isinstance(result, dict) else None
    if not isinstance(message_id, str) or not 4 <= len(message_id) <= 255:
        raise OfferSesDispatchError("OFFER_SES_PROVIDER_OUTCOME_UNCERTAIN")
    return {
        "tenant_id": tenant_id, "offer_id": offer_id,
        "source_revision": source.source_revision,
        "provider": "AWS_SES",
        "provider_message_id": message_id,
        "provider_accepted": True,
        "recipient_delivered": False,
        "candidate_accepted": False,
        "employee_admitted": False,
        "correlation_id": correlation,
    }


# ARTIFACT: tools/eos/saas/hr/offer_ses_dispatch_adapter.py
# VERSION: v1.0.1-STRICT-SECURE-PORTAL-URL
# AUTHORITY BOUNDARY: Caller validates EOS sender/recipient evidence and manages transaction; adapter only invokes SES.
# TENANT POSTURE: Exact tenant, offer, candidate and revision are tied to one claimed outbox intent.
# FAIL-CLOSED POSTURE: No signed custody, verified recipient, secure portal or SES config means no provider call; SES acceptance never means delivery.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
