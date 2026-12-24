"""KMS-encrypted candidate activation notice envelope tests.
TITLE: Candidate activation delivery outbox unit certification.
VERSION: v1.0.1-CANDIDATE-ACTIVATION-DELIVERY-OUTBOX-TEST
AUTHORITY: Synthetic KMS/outbox records only; no live dispatch authority.
EPITOME: Verify encrypted notice custody, transaction binding and worker lease/decryption.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_candidate_activation_delivery_outbox.py
COLLABORATION / OWNERSHIP: WILSY EOS candidate activation, security and privacy owners.
CERTIFICATION / UPDATE DATE: 2026-12-24.
CHANGELOG: v1.0.1-CANDIDATE-ACTIVATION-DELIVERY-OUTBOX-TEST records the sovereign certification boundary for encrypted activation notice custody.
COMPLIANCE: POPIA section 19; GDPR Article 32; AWS KMS and MongoDB transaction controls.
SECURITY / PRIVACY POSTURE: Synthetic test data only; recipient and challenge remain inside the encrypted envelope.
TENANT BOUNDARY: Exact tenant, candidate, principal and profile binding.
TENANT BOUNDARY / POSTURE: Tenant, candidate, principal, profile and authority bindings are exact and isolated.
AUTHORITY BOUNDARY: Synthetic records only; no live candidate authorization, sender approval or SES dispatch.
FINANCIAL AUTHORITY BOUNDARY: None.
"""

from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import Mock
import base64
import hashlib
import json

import pytest

from tools.eos.saas.hr.candidate_activation_delivery_outbox import (
    CandidateActivationDeliveryOutbox, CandidateActivationOutboxError,
)

KEY = "arn:aws:kms:af-south-1:123456789012:key/abc-123"
NOW = datetime(2026, 12, 10, 12, 0, tzinfo=timezone.utc)
AUTHORITY = SimpleNamespace(
    tenant_id="tenant-A", candidate_id="candidate-A", principal_id="principal-A",
    profile_reference="profile-A", authorization_id="auth-A", authorization_version=2,
    legal_basis="RECORDED_BASIS", authorization_evidence_reference="evidence-auth",
    recipient_email_sha3_512=hashlib.sha3_512(b"candidate@example.com").hexdigest(),
    contact_source_reference="contact-source-A", sender_policy_id="sender-A", sender_policy_version=4,
    sender_email="approved@wilsyos.co.za",
    ses_identity_arn="arn:aws:ses:af-south-1:123456789012:identity/wilsyos.co.za",
    configuration_set="candidate-activation-delivery",
    activation_hostname="activate.wilsyos.co.za",
)

class Session:
    in_transaction = True


def test_activation_outbox_encrypts_recipient_challenge_and_authority_together():
    token = "challenge-secret-" + "x" * 48
    kms = Mock()
    kms.encrypt.return_value = {"KeyId": KEY, "CiphertextBlob": b"encrypted-ciphertext"}
    current, events = Mock(), Mock()
    outbox = CandidateActivationDeliveryOutbox(
        current, events, kms_client=kms, key_id=KEY, region_name="af-south-1"
    )
    outbox_id = outbox.enqueue(
        tenant_id="tenant-A", candidate_id="candidate-A", principal_id="principal-A",
        challenge_token=token, expires_at=NOW + timedelta(minutes=15),
        notice_authority=AUTHORITY, recipient_email="candidate@example.com", session=Session(),
    )
    row = current.insert_one.call_args.args[0]
    assert outbox_id == row["outbox_id"]
    assert token not in str(row)
    assert "candidate@example.com" not in str(row)
    assert row["ciphertext_base64"] == base64.b64encode(b"encrypted-ciphertext").decode()
    assert row["authorization_id"] == "auth-A"
    assert row["sender_policy_id"] == "sender-A"
    encrypted_plaintext = kms.encrypt.call_args.kwargs["Plaintext"]
    envelope = json.loads(encrypted_plaintext)
    assert envelope["recipient_email"] == "candidate@example.com"
    assert envelope["challenge_token"] == token
    assert envelope["authorization_version"] == 2
    assert envelope["recipient_email_sha3_512"] == hashlib.sha3_512(b"candidate@example.com").hexdigest()
    assert envelope["contact_source_reference"] == "contact-source-A"
    assert envelope["sender_policy_version"] == 4
    assert kms.encrypt.call_args.kwargs["EncryptionContext"]["purpose"] == "WILSY_CANDIDATE_ACTIVATION"
    events.insert_one.assert_called_once()


def test_activation_outbox_fails_closed_without_kms_key():
    with pytest.raises(CandidateActivationOutboxError, match="KEY_ARN_REQUIRED"):
        CandidateActivationDeliveryOutbox(
            Mock(), Mock(), kms_client=Mock(), key_id="", region_name="af-south-1"
        )


def test_activation_outbox_requires_transaction():
    outbox = CandidateActivationDeliveryOutbox(
        Mock(), Mock(), kms_client=Mock(), key_id=KEY, region_name="af-south-1"
    )
    with pytest.raises(CandidateActivationOutboxError, match="TRANSACTION_REQUIRED"):
        outbox.enqueue(
            tenant_id="tenant-A", candidate_id="candidate-A", principal_id="principal-A",
            challenge_token="x" * 64, expires_at=NOW + timedelta(minutes=15),
            notice_authority=AUTHORITY, recipient_email="candidate@example.com", session=object(),
        )


def test_activation_outbox_leases_and_decrypts_complete_notice_envelope():
    token = "challenge-secret-" + "y" * 48
    envelope = {
        "schema": "WILSY_CANDIDATE_ACTIVATION_NOTICE_V1",
        "tenant_id": "tenant-A", "candidate_id": "candidate-A", "principal_id": "principal-A",
        "profile_reference": "profile-A", "recipient_email": "candidate@example.com",
        "challenge_token": token, "expires_at": (NOW + timedelta(minutes=15)).isoformat(),
        "authorization_id": "auth-A", "authorization_version": 2,
        "legal_basis": "RECORDED_BASIS", "authorization_evidence_reference": "evidence-auth",
        "recipient_email_sha3_512": hashlib.sha3_512(b"candidate@example.com").hexdigest(),
        "contact_source_reference": "contact-source-A", "sender_policy_id": "sender-A", "sender_policy_version": 4,
        "sender_email": "approved@wilsyos.co.za",
        "ses_identity_arn": "arn:aws:ses:af-south-1:123456789012:identity/wilsyos.co.za",
        "configuration_set": "candidate-activation-delivery",
        "activation_hostname": "activate.wilsyos.co.za",
    }
    kms = Mock()
    kms.decrypt.return_value = {"KeyId": KEY, "Plaintext": json.dumps(envelope).encode()}
    current, events = Mock(), Mock()
    digest = hashlib.sha3_512(token.encode()).hexdigest()
    current.find_one_and_update.return_value = {
        "tenant_id": "tenant-A", "candidate_id": "candidate-A", "principal_id": "principal-A",
        "outbox_id": "HRA-OUTBOX-1", "state": "IN_FLIGHT", "worker_id": "worker-A",
        "lease_expires_at": NOW + timedelta(minutes=3), "expires_at": NOW + timedelta(minutes=15),
        "challenge_digest": digest, "authorization_id": "auth-A", "authorization_version": 2,
        "sender_policy_id": "sender-A", "sender_policy_version": 4,
        "profile_reference_digest": hashlib.sha3_512(b"profile-A").hexdigest(),
        "kms_key_id": KEY, "ciphertext_base64": base64.b64encode(b"cipher").decode(),
        "encryption_context": {
            "purpose": "WILSY_CANDIDATE_ACTIVATION", "tenant_id": "tenant-A",
            "candidate_id": "candidate-A", "principal_id": "principal-A",
            "challenge_digest": digest, "authorization_id": "auth-A",
            "authorization_version": "2", "sender_policy_id": "sender-A",
            "sender_policy_version": "4",
            "profile_reference_digest": hashlib.sha3_512(b"profile-A").hexdigest(),
        },
    }
    outbox = CandidateActivationDeliveryOutbox(
        current, events, kms_client=kms, key_id=KEY, region_name="af-south-1"
    )
    receipt = outbox.decrypt_for_admitted_worker(
        outbox_id="HRA-OUTBOX-1", tenant_id="tenant-A", worker_id="worker-A", session=Session()
    )
    assert receipt["challenge_token"] == token
    assert receipt["recipient_email"] == "candidate@example.com"
    assert receipt["authorization_id"] == "auth-A"
    assert receipt["recipient_email_sha3_512"] == hashlib.sha3_512(b"candidate@example.com").hexdigest()
    assert receipt["contact_source_reference"] == "contact-source-A"
    assert receipt["sender_policy_id"] == "sender-A"
    assert receipt["state"] == "IN_FLIGHT"
    assert receipt["outbox_id"] == "HRA-OUTBOX-1"
    assert current.find_one_and_update.call_args.args[0]["state"] == "PENDING_DISPATCH"
    assert current.find_one_and_update.call_args.kwargs["return_document"] is True

# ARTIFACT: Candidate activation delivery outbox unit certification.
# VERSION: v1.0.1-CANDIDATE-ACTIVATION-DELIVERY-OUTBOX-TEST
# AUTHORITY BOUNDARY: Synthetic encrypted outbox records only; no live SES dispatch.
# TENANT POSTURE: Exact tenant/candidate/principal/profile binding; no cross-tenant authority.
# FAIL-CLOSED POSTURE: Missing key, transaction or worker lease denies custody operations.
# FINANCIAL AUTHORITY BOUNDARY: None.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
