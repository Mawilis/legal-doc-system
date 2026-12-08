"""TITLE: WILSY OS Candidate Activation SES Production Readiness.
VERSION: v1.0.1-SES-DESTINATIONS-READBACK
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Independently check SES account, platform-domain verification,
    DKIM and event-configuration readiness before any activation email send.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/candidate_portal_ses_readiness.py
COLLABORATION / OWNERSHIP: AWS SES account operations; candidate activation
    worker; platform DNS owner and deployment trust operations.
CERTIFICATION / UPDATE DATE: 2026-12-08.
CHANGELOG: v1.0.1-SES-DESTINATIONS-READBACK reads actual SESv2 configuration-set event destinations from GetConfigurationSetEventDestinations instead of treating them as a GetConfigurationSet payload.\nHISTORICAL CHANGELOG: v1.0.0-WILSYOS-PLATFORM-SENDER-GATE establishes read-only exact
    domain/region SES production gate with explicit unresolved reasons.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No provider keys or identities logged; no sending,
    DNS provisioning, domain registration or provider state mutation.
TENANT BOUNDARY: This source only governs WILSY OS platform-managed sender,
    never a paying tenant's independently approved custom sender.
AUTHORITY BOUNDARY: Provider verification does not grant IAM worker roles or
    candidate enrollment; authorization must be proven independently.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Any, Mapping

VERSION = "v1.0.1-SES-DESTINATIONS-READBACK"
DOMAIN = "wilsyos.co.za"
SENDER = "notifications@wilsyos.co.za"
REGION = "af-south-1"


class CandidateSenderReadinessError(RuntimeError):
    """Bounded provider-read denial without exposing credentials or PII."""

    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


@dataclass(frozen=True)
class CandidateSenderReadiness:
    """Conservative account-level and exact platform-identity projection."""

    platform_domain: str
    sender_email: str
    region: str
    account_production_access: bool
    account_sending_enabled: bool
    domain_verified_for_sending: bool
    dkim_verified: bool
    configuration_set_verified: bool
    ready: bool
    blockers: tuple[str, ...]


def check_candidate_platform_sender(*, ses_client: Any,
                                   configuration_set: str,
                                   region: str = REGION) -> CandidateSenderReadiness:
    """Read SES account and domain state without provisioning or sending.

    All returned fields are sourced from SESv2 and fail closed on any
    unexpected response. DNS ownership, IAM, contact and recipient verification
    must be independently certified before using the sender.
    """
    if region != REGION or ses_client is None or getattr(
        getattr(ses_client, "meta", None), "region_name", None,
    ) != REGION:
        raise CandidateSenderReadinessError("CANDIDATE_SENDER_REGION_INVALID")
    if not isinstance(configuration_set, str) or not re.fullmatch(
        r"[A-Za-z0-9_-]{1,64}", configuration_set,
    ):
        raise CandidateSenderReadinessError("CANDIDATE_SENDER_CONFIGURATION_INVALID")
    try:
        account = ses_client.get_account()
        identity = ses_client.get_email_identity(EmailIdentity=DOMAIN)
        configuration = ses_client.get_configuration_set(
            ConfigurationSetName=configuration_set,
        )
        destinations = ses_client.get_configuration_set_event_destinations(
            ConfigurationSetName=configuration_set,
        )
    except Exception as exc:
        raise CandidateSenderReadinessError(
            "CANDIDATE_SENDER_PROVIDER_READ_UNAVAILABLE",
        ) from exc
    if not all(isinstance(x, Mapping) for x in (
        account, identity, configuration, destinations,
    )):
        raise CandidateSenderReadinessError("CANDIDATE_SENDER_SOURCE_INVALID")

    production = account.get("ProductionAccessEnabled") is True
    sending = account.get("SendingEnabled") is True
    domain = identity.get("VerifiedForSendingStatus") is True
    dkim = identity.get("DkimAttributes", {})
    if not isinstance(dkim, Mapping):
        raise CandidateSenderReadinessError("CANDIDATE_SENDER_DKIM_INVALID")
    verified_dkim = dkim.get("Status") == "SUCCESS"
    # Event destinations must be explicitly and currently enabled; a
    # configuration set without delivery feedback is not production ready.
    destinations = destinations.get("EventDestinations", [])
    has_receipts = isinstance(destinations, list) and any(
        isinstance(destination, Mapping)
        and destination.get("Enabled") is True
        and isinstance(destination.get("MatchingEventTypes"), list)
        and {"DELIVERY", "BOUNCE", "COMPLAINT"}.issubset(
            set(destination["MatchingEventTypes"])
        )
        and any(isinstance(destination.get(target), Mapping) for target in (
            "SnsDestination", "EventBridgeDestination", "KinesisFirehoseDestination",
            "CloudWatchDestination",
        ))
        for destination in destinations
    )
    blockers = tuple(code for failed, code in (
        (not production, "SES_PRODUCTION_ACCESS_REQUIRED"),
        (not sending, "SES_ACCOUNT_SENDING_DISABLED"),
        (not domain, "WILSYOS_DOMAIN_SENDER_NOT_VERIFIED"),
        (not verified_dkim, "WILSYOS_DKIM_NOT_VERIFIED"),
        (not has_receipts, "SES_DELIVERY_EVENTS_NOT_CONFIGURED"),
    ) if failed)
    return CandidateSenderReadiness(
        platform_domain=DOMAIN, sender_email=SENDER, region=REGION,
        account_production_access=production, account_sending_enabled=sending,
        domain_verified_for_sending=domain, dkim_verified=verified_dkim,
        configuration_set_verified=has_receipts,
        ready=not blockers, blockers=blockers,
    )


# ARTIFACT: tools/eos/saas/hr/candidate_portal_ses_readiness.py
# VERSION: v1.0.1-SES-DESTINATIONS-READBACK
# AUTHORITY BOUNDARY: Read-only provider state is not IAM or domain ownership.
# TENANT POSTURE: Exact WILSY OS platform sender only.
# FAIL-CLOSED POSTURE: Missing feedback, DKIM, identity or account denies.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
