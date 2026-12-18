"""TITLE: WILSY EOS HR18 protected candidate signing response-custody resolver.
VERSION: v1.1.0-FULL-PROVIDER-SCOPE-BOUND
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Admit only an independently held, provider-signed candidate offer response after exact immutable artifact digest, source, signer enrollment and revision checks.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/offer_candidate_signing_custody.py
COLLABORATION / OWNERSHIP: HR18 canonical offer source, signed candidate response command, protected object readback, approved external signer trust and private acceptance orchestrator.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.1.0-FULL-PROVIDER-SCOPE-BOUND passes the complete verified candidate response scope into protected-byte custody readback; provider references remain non-authorizing.\nHISTORICAL CHANGELOG: v1.0.1-BSON-SIGNED-TIME-BOUND normalizes trusted BSON signed_at to UTC, validates deterministic issuer bytes, limits protected artifact size and repairs strict signature-error handling.\nHISTORICAL CHANGELOG: v1.0.0-EXACT-SIGNED-RESPONSE-CUSTODY establishes exact tenant/signer trust and immutable artifact digest readback.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; ECT Act.
SECURITY / PRIVACY POSTURE: No private signing keys, ID scans, external URLs, token or candidate PII in output; caller owns protected object access.
TENANT BOUNDARY: Every lookup and verified hash binds exact tenant, offer, candidate, principal, revision, offer/document digest and response evidence.
AUTHORITY BOUNDARY: Private server-side read-only adapter; not signer enrollment, candidate authentication, acceptance, provider identity validation or production signing admission by itself.
FINANCIAL AUTHORITY BOUNDARY: No payment, payroll, employment, IAM or banking authority.
"""

from __future__ import annotations

import base64
import binascii
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha3_512
import hmac
import re
from typing import Any, Callable, Mapping

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from pymongo.errors import PyMongoError

from tools.eos.saas.hr.offer_candidate_response_command import SignedCandidateResponse
from tools.eos.saas.hr.offer_candidate_portal_review import VerifiedCandidateReviewSource
from tools.eos.saas.hr.offer_candidate_response_s3_custody import OfferCandidateResponseCustodyScope


class CandidateSigningCustodyError(ValueError):
    """A stable fail-closed error without revealing protected tenant or candidate evidence."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


@dataclass(frozen=True, slots=True)
class AdmittedCandidateSigningEvidence:
    """Private verified provider signing response, not a public signer grant.

    The caller must independently authenticate the candidate/session, perform
    the full candidate offer review and call the canonical transactional response
    command. This result never conveys employee or IAM status.
    """

    response: SignedCandidateResponse
    response_signature_base64: str
    approved_signer_trust: Mapping[str, Any]
    artifact_sha3_512: str
    response_custody_reference: str


class CandidateSigningCustodyResolver:
    """Read exact-tenant provider response and signer approvals in one caller-owned session.

    The object reader is an already-authorized, protected immutable storage
    adapter, which returns the *actual* artifact bytes. A signed metadata record
    alone is not proof that the evidence body exists or matches its digest.
    Neither the database record nor candidate input can appoint a signer.
    """

    RECORD_COLLECTION = "hr_offer_candidate_signed_response_custody"
    TRUST_COLLECTION = "hr_offer_candidate_signer_trust"

    def __init__(
        self, *, records: Any, signer_trust: Any,
        read_protected_bytes: Callable[[str, str, str, str], bytes],
        read_protected_bytes_for_scope: Callable[[OfferCandidateResponseCustodyScope, str], bytes] | None = None,
    ) -> None:
        if records is None or signer_trust is None or not callable(read_protected_bytes):
            raise CandidateSigningCustodyError("HR18_SIGNING_CUSTODY_ADAPTER_REQUIRED")
        self.records = records
        self.signer_trust = signer_trust
        self.read_protected_bytes = read_protected_bytes
        self.read_protected_bytes_for_scope = read_protected_bytes_for_scope

    @staticmethod
    def _utc(value: Any, label: str) -> datetime:
        """Normalize Mongo BSON UTC dates only; reject missing or client-derived times."""
        if not isinstance(value, datetime):
            raise CandidateSigningCustodyError("HR18_SIGNING_" + label + "_INVALID")
        if value.tzinfo is None:
            # Mongo stores datetime as UTC and decodes as naive by default.
            value = value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)

    @staticmethod
    def _digest(value: Any, label: str) -> str:
        """Constrain independent evidence fingerprints to SHA3-512 hex format."""
        if not isinstance(value, str) or re.fullmatch(r"[0-9a-f]{128}", value) is None:
            raise CandidateSigningCustodyError("HR18_SIGNING_" + label + "_INVALID")
        return value

    def resolve(
        self, *, source: VerifiedCandidateReviewSource,
        authenticated_candidate_principal_id: str,
        evidence_reference: str, now: datetime, session: Any,
    ) -> AdmittedCandidateSigningEvidence:
        """Verify provider-signed response against independent source and actual artifact.

        The caller owns the Mongo transaction and current candidate-auth
        admission. A signer approval must be in force at signing time and
        review time, made by a different authorized principal from the enrolled
        signer; provider custody must be state VERIFIED and unrevoked. No
        acceptance write is performed here. A protected storage outage denies
        without falling back to a metadata-only digest claim.
        """
        if session is None:
            raise CandidateSigningCustodyError("HR18_SIGNING_TRANSACTION_REQUIRED")
        if not isinstance(source, VerifiedCandidateReviewSource):
            raise CandidateSigningCustodyError("HR18_SIGNING_SOURCE_REQUIRED")
        if not isinstance(authenticated_candidate_principal_id, str) or (
            source.authenticated_candidate_principal_id != authenticated_candidate_principal_id
        ):
            raise CandidateSigningCustodyError("HR18_SIGNING_CANDIDATE_SESSION_DENIED")
        if not isinstance(evidence_reference, str) or re.fullmatch(
            r"[A-Za-z0-9][A-Za-z0-9._:/-]{8,239}", evidence_reference
        ) is None:
            raise CandidateSigningCustodyError("HR18_SIGNING_REFERENCE_INVALID")
        instant = self._utc(now, "CLOCK")
        if source.offer_state != "SENT" or source.signed_document_state != "SIGNED_CUSTODY_VERIFIED":
            raise CandidateSigningCustodyError("HR18_SIGNING_SOURCE_NOT_CURRENT")
        scope = {
            "tenant_id": source.tenant_id,
            "offer_id": source.offer_id,
            "offer_revision": source.offer_revision,
            "candidate_id": source.candidate_id,
            "authenticated_candidate_principal_id": authenticated_candidate_principal_id,
            "offer_fingerprint": source.offer_fingerprint,
            "document_sha3_512": source.signed_document_sha3_512,
            "signature_evidence_reference": evidence_reference,
            "state": "VERIFIED",
            "revoked_at": None,
        }
        try:
            record = self.records.find_one(scope, session=session)
        except PyMongoError as exc:
            raise CandidateSigningCustodyError("HR18_SIGNING_CUSTODY_READ_UNAVAILABLE") from exc
        if not isinstance(record, Mapping):
            raise CandidateSigningCustodyError("HR18_SIGNING_CUSTODY_NOT_ADMITTED")
        if record.get("provider_verification") != "VERIFIED" or record.get("protected_object_state") != "IMMUTABLE":
            raise CandidateSigningCustodyError("HR18_SIGNING_PROVIDER_CUSTODY_UNVERIFIED")
        stored_digest = self._digest(record.get("signature_evidence_sha3_512"), "ARTIFACT_DIGEST")
        if not isinstance(record.get("signed_response"), Mapping):
            raise CandidateSigningCustodyError("HR18_SIGNING_RESPONSE_RECORD_INVALID")
        signed_fields = dict(record["signed_response"])
        raw_signed_at = signed_fields.get("signed_at")
        signed_fields["signed_at"] = self._utc(raw_signed_at, "SIGNED_TIME")
        allowed = set(SignedCandidateResponse.__dataclass_fields__)
        if set(signed_fields) != allowed:
            raise CandidateSigningCustodyError("HR18_SIGNING_RESPONSE_SCHEMA_INVALID")
        try:
            response = SignedCandidateResponse(**signed_fields)
            signed_payload = response.signed_payload()
        except (TypeError, ValueError) as exc:
            raise CandidateSigningCustodyError("HR18_SIGNING_RESPONSE_RECORD_INVALID") from exc
        for field, value in (
            ("tenant_id", source.tenant_id),
            ("offer_id", source.offer_id),
            ("offer_revision", source.offer_revision),
            ("offer_fingerprint", source.offer_fingerprint),
            ("candidate_id", source.candidate_id),
            ("authenticated_candidate_principal_id", authenticated_candidate_principal_id),
            ("document_sha3_512", source.signed_document_sha3_512),
            ("signature_evidence_reference", evidence_reference),
            ("signature_evidence_sha3_512", stored_digest),
        ):
            if getattr(response, field) != value:
                raise CandidateSigningCustodyError("HR18_SIGNING_RESPONSE_SOURCE_MISMATCH")
        if response.decision not in ("ACCEPT", "DECLINE"):
            raise CandidateSigningCustodyError("HR18_SIGNING_DECISION_INVALID")
        signed_at = self._utc(response.signed_at, "SIGNED_TIME")
        if signed_at > instant:
            raise CandidateSigningCustodyError("HR18_SIGNING_FUTURE_RESPONSE")
        trust_scope = {
            "tenant_id": source.tenant_id,
            "issuer_id": response.signer_issuer_id,
            "key_id": response.signer_key_id,
            "approval_status": "APPROVED",
            "revoked_at": None,
        }
        try:
            trust = self.signer_trust.find_one(trust_scope, session=session)
        except PyMongoError as exc:
            raise CandidateSigningCustodyError("HR18_SIGNING_TRUST_READ_UNAVAILABLE") from exc
        if not isinstance(trust, Mapping):
            raise CandidateSigningCustodyError("HR18_SIGNING_TRUST_NOT_ADMITTED")
        public_key_base64 = trust.get("public_key_base64")
        response_signature_base64 = record.get("response_signature_base64")
        if not isinstance(public_key_base64, str) or not public_key_base64:
            raise CandidateSigningCustodyError("HR18_SIGNING_PUBLIC_KEY_INVALID")
        if not isinstance(response_signature_base64, str) or not response_signature_base64:
            raise CandidateSigningCustodyError("HR18_SIGNING_SIGNATURE_INVALID")
        if (
            not isinstance(trust.get("approved_by_principal_id"), str)
            or not isinstance(trust.get("enrolled_by_principal_id"), str)
            or not trust["approved_by_principal_id"]
            or trust["approved_by_principal_id"] in (
                trust["enrolled_by_principal_id"], authenticated_candidate_principal_id
            )
        ):
            raise CandidateSigningCustodyError("HR18_SIGNING_TRUST_MAKER_CHECKER_INVALID")
        approved_at = self._utc(trust.get("approved_at"), "TRUST_APPROVAL_TIME")
        valid_from = self._utc(trust.get("valid_from"), "TRUST_START_TIME")
        valid_until = self._utc(trust.get("valid_until"), "TRUST_END_TIME")
        if not (approved_at <= signed_at and valid_from <= signed_at <= instant < valid_until):
            raise CandidateSigningCustodyError("HR18_SIGNING_TRUST_NOT_CURRENT")
        try:
            pub = base64.b64decode(public_key_base64, validate=True)
            sig = base64.b64decode(response_signature_base64, validate=True)
            if len(pub) != 32 or len(sig) != 64:
                raise ValueError("invalid signature length")
            Ed25519PublicKey.from_public_bytes(pub).verify(sig, signed_payload)
        except (TypeError, ValueError, InvalidSignature, binascii.Error) as exc:
            raise CandidateSigningCustodyError("HR18_SIGNING_SIGNATURE_INVALID") from exc
        if not isinstance(record.get("storage_reference"), str) or not record["storage_reference"]:
            raise CandidateSigningCustodyError("HR18_SIGNING_STORAGE_NOT_ADMITTED")
        try:
            scope = OfferCandidateResponseCustodyScope(
                tenant_id=source.tenant_id,
                offer_id=source.offer_id,
                candidate_id=source.candidate_id,
                offer_revision=source.offer_revision,
                offer_fingerprint=source.offer_fingerprint,
                document_sha3_512=source.signed_document_sha3_512,
                evidence_reference=evidence_reference,
            )
            if self.read_protected_bytes_for_scope is not None:
                bytes_body = self.read_protected_bytes_for_scope(
                    scope, record["storage_reference"],
                )
            else:
                bytes_body = self.read_protected_bytes(
                    source.tenant_id, source.offer_id,
                    evidence_reference, record["storage_reference"],
                )
        except Exception as exc:
            raise CandidateSigningCustodyError("HR18_SIGNING_ARTIFACT_READ_UNAVAILABLE") from exc
        if not isinstance(bytes_body, bytes) or not 1 <= len(bytes_body) <= 10 * 1024 * 1024:
            raise CandidateSigningCustodyError("HR18_SIGNING_ARTIFACT_UNAVAILABLE")
        actual_digest = sha3_512(bytes_body).hexdigest()
        if not hmac.compare_digest(actual_digest, stored_digest):
            raise CandidateSigningCustodyError("HR18_SIGNING_ARTIFACT_DIGEST_MISMATCH")
        return AdmittedCandidateSigningEvidence(
            response=response,
            response_signature_base64=record["response_signature_base64"],
            approved_signer_trust={
                "tenant_id": source.tenant_id,
                "issuer_id": response.signer_issuer_id,
                "key_id": response.signer_key_id,
                "approval_status": "APPROVED",
                "public_key_base64": trust["public_key_base64"],
            },
            artifact_sha3_512=actual_digest,
            response_custody_reference=evidence_reference,
        )


# ARTIFACT: tools/eos/saas/hr/offer_candidate_signing_custody.py
# VERSION: v1.1.0-FULL-PROVIDER-SCOPE-BOUND
# AUTHORITY BOUNDARY: Private, read-only protected provider evidence and trust resolver; EOS owns independent candidate authentication and approval.
# TENANT POSTURE: Exact tenant/offer/candidate/offer revision/principal/document and immutable artifact bytes.
# FAIL-CLOSED POSTURE: Missing approval, forged signature, stale source, revoked custody or inconsistent object hash denies response.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
