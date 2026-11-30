"""TITLE: WILSY Signed Ownership Provider Boundary Certificate
VERSION: v1.0.0
AUTHORITY: Isolated signed synthetic claims, never authentic corporate evidence.
EPITOME: Prove successful construction requires both independently rooted
signatures and every exact scope/currentness/mandate binding.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_tenant_ownership_signed_provider.py
COLLABORATION / OWNERSHIP: EOS ownership verifier, trust-root and lifecycle contracts.
CERTIFICATION / UPDATE DATE: 2026-11-30
CHANGELOG: v1.0.0 adds positive signature and adversarial source/authority tests.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Only temporary test keys and opaque source references.
TENANT BOUNDARY: Canonical constants used solely to exercise scope restrictions.
AUTHORITY BOUNDARY: Test roots/signatures never leave the test process or enroll.
FINANCIAL AUTHORITY BOUNDARY: None; Kennel EOS exclusively.
"""
from __future__ import annotations

from copy import deepcopy
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
import pytest

from tools.eos.auth import tenant_ownership_signed_provider as provider
from tools.eos.auth.tenant_ownership_trust_root_registry import (
    ROOT_SCOPE, RECOVERY_SCOPE, SOLO_FOUNDER_TENANT,
    SOLO_FOUNDER_RECOVERY_DECISION, SOLO_FOUNDER_MANDATE_SHA256, TrustRootRecord,
)
from tools.eos.auth.tenant_ownership_verifier import (
    TenantOwnershipOperation, TenantOwnershipVerificationError,
    TenantOwnershipVerificationRequest, VerifiedTenantOwnershipEvidence,
)

NOW = datetime(2026, 11, 30, tzinfo=timezone.utc)
ISSUER = SOLO_FOUNDER_TENANT + ":test-issuer"
RECOVERY = SOLO_FOUNDER_TENANT + ":test-recovery"


class Keys:
    def __init__(self):
        self.private = Ed25519PrivateKey.generate()
        self.status = "ACTIVE"

    def key_status(self, key_reference, revision, at):
        return self.status

    def public_key(self, key_reference, revision):
        return self.private.public_key()


class Source:
    def __init__(self, body):
        self.body = body
        self.calls = 0

    def fetch(self, request):
        self.calls += 1
        return self.body


def root(reference, scope, identity, keys):
    return TrustRootRecord(
        reference, sha256(keys.private.public_key().public_bytes(
            serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)).hexdigest(),
        "ZA", scope, identity, reference + ":key", 1,
        NOW - timedelta(hours=1), NOW + timedelta(hours=1),
        SOLO_FOUNDER_RECOVERY_DECISION if scope == RECOVERY_SCOPE else "test-issuer-enrollment",
        SOLO_FOUNDER_MANDATE_SHA256 if scope == RECOVERY_SCOPE else "test-issuer-proof",
        ("test-only-human",), 1, "test-governance", "test-v1", "test-governance-proof",
        NOW - timedelta(hours=1), 1,
    )


def claims():
    shared = {"tenant_id": SOLO_FOUNDER_TENANT,
              "legal_entity_reference": provider.COMPANY_REGISTRATION}
    return {
        "schema_id": "WILSY-OWNERSHIP-RECOVERY-CLAIMS/V1", **shared,
        "principal_id": provider.FOUNDER_PRINCIPAL, "operation": "GOVERNED_RECOVERY",
        "issued_at": NOW.isoformat(), "valid_until": (NOW + timedelta(minutes=2)).isoformat(),
        "issuer_root_reference": ISSUER, "issuer_key_revision": 1,
        "recovery_root_reference": RECOVERY, "recovery_key_revision": 1,
        "recovery_case_reference": SOLO_FOUNDER_RECOVERY_DECISION,
        "recovery_case_fingerprint": SOLO_FOUNDER_MANDATE_SHA256,
        "recovery_decision_reference": "test-independent-decision",
        "source_references": ["test-official-source", "test-principal-proof", "test-mandate"],
        "nonce": "test-only-nonce-0001",
        "legal_entity": {**shared, "jurisdiction": "ZA", "entity_type": "PRIVATE_COMPANY",
                         "registration_reference": provider.COMPANY_REGISTRATION,
                         "source_record_fingerprint": "a" * 128, "valid_at": NOW.isoformat()},
        "ownership_control": {**shared, "evidence_reference": "test-control",
                              "evidence_fingerprint": "b" * 128,
                              "effective_from": (NOW - timedelta(days=1)).isoformat(),
                              "effective_until": (NOW + timedelta(hours=1)).isoformat(), "current": True},
        "principal_identity": {"principal_id": provider.FOUNDER_PRINCIPAL,
                               "verified_subject_reference": "test-subject",
                               "identity_evidence_reference": "test-identity",
                               "identity_evidence_fingerprint": "c" * 128,
                               "valid_at": NOW.isoformat(), "not_revoked": True},
        "representation_mandate": {**shared, "principal_id": provider.FOUNDER_PRINCIPAL,
                                   "permitted_operation": "GOVERNED_RECOVERY",
                                   "mandate_reference": SOLO_FOUNDER_RECOVERY_DECISION,
                                   "mandate_fingerprint": SOLO_FOUNDER_MANDATE_SHA256,
                                   "effective_from": (NOW - timedelta(days=1)).isoformat(),
                                   "effective_until": (NOW + timedelta(hours=1)).isoformat(), "not_revoked": True},
    }


def fixture():
    issuer, recovery = Keys(), Keys()
    roots = {ISSUER: root(ISSUER, ROOT_SCOPE, "test-issuer", issuer),
             RECOVERY: root(RECOVERY, RECOVERY_SCOPE, "test-recovery", recovery)}
    body = claims()
    message = provider._message(provider._Claims.model_validate_json(json.dumps(body)))
    envelope = {"claims": body, "issuer_signature": issuer.private.sign(message).hex(),
                "recovery_signature": recovery.private.sign(message).hex()}
    source = Source(json.dumps(envelope).encode())
    verifier = provider.SignedTenantOwnershipEvidenceVerifier(
        source=source, issuer_keys=issuer, recovery_keys=recovery,
        trust_root_reader=lambda ref, at: roots.get(ref),
        issuer_root_reference=ISSUER, recovery_root_reference=RECOVERY, clock=lambda: NOW,
    )
    request = TenantOwnershipVerificationRequest(SOLO_FOUNDER_TENANT,
        provider.COMPANY_REGISTRATION, provider.FOUNDER_PRINCIPAL,
        TenantOwnershipOperation.GOVERNED_RECOVERY, NOW)
    return verifier, request, source, roots, issuer, recovery


def test_only_two_independently_rooted_real_signatures_issue_opaque_result():
    verifier, request, _, _, _, _ = fixture()
    evidence = verifier.verify(request)
    assert type(evidence) is VerifiedTenantOwnershipEvidence
    assert evidence.request == request
    assert evidence.representation_mandate.mandate_fingerprint == SOLO_FOUNDER_MANDATE_SHA256
    assert evidence.recovery_authorization is not None
    assert evidence.recovery_authorization.independent_of_current_owner is True
    assert len(evidence.provenance.semantic_fingerprint) == 128
    with pytest.raises(TenantOwnershipVerificationError):
        VerifiedTenantOwnershipEvidence()


@pytest.mark.parametrize("field,value", [
    ("tenant_id", "another-tenant"), ("principal_id", "another-principal"),
    ("legal_entity_reference", "another-company"),
    ("operation", TenantOwnershipOperation.TENANT_GENESIS),
])
def test_wrong_request_scope_denies_before_source_read(field, value):
    verifier, request, source, _, _, _ = fixture()
    with pytest.raises(TenantOwnershipVerificationError, match="REQUEST_SCOPE_DENIED"):
        verifier.verify(replace(request, **{field: value}))
    assert source.calls == 0


@pytest.mark.parametrize("signature", ["issuer_signature", "recovery_signature"])
def test_either_invalid_signature_denies(signature):
    verifier, request, source, _, _, _ = fixture()
    body = json.loads(source.body)
    body[signature] = "00" * 64
    source.body = json.dumps(body).encode()
    with pytest.raises(TenantOwnershipVerificationError, match="EVIDENCE_INVALID"):
        verifier.verify(request)


@pytest.mark.parametrize("which", [ISSUER, RECOVERY])
def test_unenrolled_or_revoked_root_denies(which):
    verifier, request, _, roots, _, _ = fixture()
    roots.pop(which)
    with pytest.raises(TenantOwnershipVerificationError, match="ENROLLED_ROOTS_REQUIRED"):
        verifier.verify(request)


@pytest.mark.parametrize("field", ["issuer_identity", "key_id"])
def test_distinct_technical_authorities_cannot_collapse_to_one_root(field):
    verifier, request, _, roots, _, _ = fixture()
    roots[RECOVERY] = replace(roots[RECOVERY], **{field: getattr(roots[ISSUER], field)})
    with pytest.raises(TenantOwnershipVerificationError, match="ENROLLED_ROOTS_REQUIRED"):
        verifier.verify(request)


def test_claim_tampering_fails_even_when_both_signatures_are_well_formed():
    verifier, request, source, _, _, _ = fixture()
    body = json.loads(source.body)
    body["claims"]["ownership_control"]["evidence_reference"] = "tampered-control"
    source.body = json.dumps(body).encode()
    with pytest.raises(TenantOwnershipVerificationError, match="EVIDENCE_INVALID"):
        verifier.verify(request)


@pytest.mark.parametrize("change", ["mandate", "principal", "expired", "duplicate", "extra"])
def test_bad_evidence_binding_cannot_issue_positive_result(change):
    verifier, request, source, _, _, _ = fixture()
    body = deepcopy(json.loads(source.body))
    if change == "mandate":
        body["claims"]["representation_mandate"]["mandate_fingerprint"] = "0" * 64
    elif change == "principal":
        body["claims"]["principal_identity"]["principal_id"] = "different-principal"
    elif change == "expired":
        body["claims"]["valid_until"] = NOW.isoformat()
    elif change == "extra":
        body["claims"]["grants_owner"] = True
    source.body = json.dumps(body).encode()
    if change == "duplicate":
        source.body = source.body.replace(b'"claims":', b'"claims":{},"claims":', 1)
    with pytest.raises(TenantOwnershipVerificationError, match="EVIDENCE_INVALID"):
        verifier.verify(request)


@pytest.mark.parametrize("endpoint", ["http://example.test/recovery", "https://u:p@example.test/recovery",
                                     "https://example.test/recovery?q=token", "https://example.test/recovery#fragment"])
def test_provider_transport_configuration_rejects_insecure_or_ambiguous_urls(endpoint):
    with pytest.raises(TenantOwnershipVerificationError, match="CONFIGURATION_INVALID"):
        provider.HTTPSOwnershipClaimsSource(endpoint=endpoint, token="test-token-00000000")


# ARTIFACT: tests/unit/test_tenant_ownership_signed_provider.py
# VERSION: v1.0.0
# AUTHORITY BOUNDARY: Synthetic evidence only; no real issuer or enrollment.
# TENANT POSTURE: Wrong tenant, company, principal and operation denied.
# FAIL-CLOSED POSTURE: Both signatures, independent roots, exact mandate and current claims required.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
