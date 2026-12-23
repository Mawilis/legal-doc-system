"""TITLE: KMS-encrypted candidate activation outbox unit tests.
VERSION: v1.0.0-CANDIDATE-ACTIVATION-OUTBOX-TEST
AUTHORITY: Synthetic KMS client only.
EPITOME: Verify activation tokens are encrypted before persistence and released only by worker-scoped decrypt.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_candidate_activation_delivery_outbox.py
CERTIFICATION / UPDATE DATE: 2026-12-10.
COLLABORATION / OWNERSHIP: Candidate activation and SES delivery owners.
CHANGELOG: Covers KMS encryption context, plaintext non-persistence and transaction gate.
COMPLIANCE: POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic challenge only.
TENANT BOUNDARY: Exact tenant/candidate/principal.
AUTHORITY BOUNDARY: Provider acceptance is not recipient delivery.
FINANCIAL EXECUTION AUTHORITY: None.
"""
from datetime import datetime, timedelta, timezone
from unittest.mock import Mock
from types import SimpleNamespace
import base64

import pytest

from tools.eos.saas.hr.candidate_activation_delivery_outbox import (
    CandidateActivationDeliveryOutbox, CandidateActivationOutboxError,
)

KEY="arn:aws:kms:af-south-1:123456789012:key/abc-123"
AUTHORITY=SimpleNamespace(tenant_id="tenant-A",candidate_id="candidate-A",principal_id="principal-A",
    profile_reference="profile-A",authorization_id="auth-A",authorization_version=2,
    legal_basis="RECORDED_BASIS",authorization_evidence_reference="evidence-auth",
    sender_policy_id="sender-A",sender_policy_version=4,sender_email="approved@wilsyos.co.za",
    ses_identity_arn="arn:aws:ses:af-south-1:123456789012:identity/wilsyos.co.za",
    configuration_set="candidate-activation-delivery",activation_hostname="activate.wilsyos.co.za")
NOW=datetime(2026,12,10,12,0,tzinfo=timezone.utc)

class Session:
    in_transaction=True

def test_activation_outbox_encrypts_token_before_persistence():
    token="challenge-secret-"+"x"*48
    kms=Mock()
    kms.encrypt.return_value={"KeyId":KEY,"CiphertextBlob":b"encrypted-ciphertext"}
    current,events=Mock(),Mock()
    outbox=CandidateActivationDeliveryOutbox(current,events,kms_client=kms,key_id=KEY,region_name="af-south-1")
    outbox_id=outbox.enqueue(tenant_id="tenant-A",candidate_id="candidate-A",
        principal_id="principal-A",challenge_token=token,
        expires_at=NOW+timedelta(minutes=15),notice_authority=AUTHORITY,
        recipient_email="candidate@example.com",session=Session())
    row=current.insert_one.call_args.args[0]
    assert outbox_id==row["outbox_id"]
    assert token not in str(row)
    assert row["ciphertext_base64"]==base64.b64encode(b"encrypted-ciphertext").decode()
    assert row["encryption_context"]["tenant_id"]=="tenant-A"
    assert row["encryption_context"]["candidate_id"]=="candidate-A"
    assert row["encryption_context"]["principal_id"]=="principal-A"
    assert row["encryption_context"]["challenge_digest"]==row["challenge_digest"]
    events.insert_one.assert_called_once()

def test_activation_outbox_fails_closed_without_kms_key():
    with pytest.raises(CandidateActivationOutboxError,match="KEY_ARN_REQUIRED"):
        CandidateActivationDeliveryOutbox(Mock(),Mock(),kms_client=Mock(),key_id="",region_name="af-south-1")

def test_activation_outbox_requires_transaction():
    outbox=CandidateActivationDeliveryOutbox(Mock(),Mock(),kms_client=Mock(),key_id=KEY,region_name="af-south-1")
    with pytest.raises(CandidateActivationOutboxError,match="TRANSACTION_REQUIRED"):
        outbox.enqueue(tenant_id="tenant-A",candidate_id="candidate-A",
            principal_id="principal-A",challenge_token="x"*64,
            expires_at=NOW+timedelta(minutes=15),notice_authority=AUTHORITY,
            recipient_email="candidate@example.com",session=object())


def test_activation_outbox_leases_before_releasing_challenge_to_worker():
    token="challenge-secret-"+"y"*48
    kms=Mock()
    kms.encrypt.return_value={"KeyId":KEY,"CiphertextBlob":b"cipher"}
    import json\n    kms.decrypt.return_value={"KeyId":KEY,"Plaintext":json.dumps({\n        "schema":"WILSY_CANDIDATE_ACTIVATION_NOTICE_V1","tenant_id":"tenant-A",\n        "candidate_id":"candidate-A","principal_id":"principal-A","profile_reference":"profile-A",\n        "recipient_email":"candidate@example.com","challenge_token":token,\n        "expires_at":(NOW+timedelta(minutes=15)).isoformat(),"authorization_id":"auth-A",\n        "authorization_version":2,"legal_basis":"RECORDED_BASIS",\n        "authorization_evidence_reference":"evidence-auth","sender_policy_id":"sender-A",\n        "sender_policy_version":4,"sender_email":"approved@wilsyos.co.za",\n        "ses_identity_arn":"arn:aws:ses:af-south-1:123456789012:identity/wilsyos.co.za",\n        "configuration_set":"candidate-activation-delivery","activation_hostname":"activate.wilsyos.co.za"\n    }).encode()}
    current,events=Mock(),Mock()
    current.find_one_and_update.return_value={
        "tenant_id":"tenant-A","candidate_id":"candidate-A","principal_id":"principal-A",
        "outbox_id":"HRA-OUTBOX-1","state":"IN_FLIGHT","worker_id":"worker-A",
        "lease_expires_at":NOW+timedelta(minutes=3),"expires_at":NOW+timedelta(minutes=15),
        "challenge_digest":__import__("hashlib").sha3_512(token.encode()).hexdigest(),\n        "authorization_id":"auth-A","authorization_version":2,"sender_policy_id":"sender-A",\n        "sender_policy_version":4,"profile_reference_digest":__import__("hashlib").sha3_512(b"profile-A").hexdigest(),
        "kms_key_id":KEY,"ciphertext_base64":base64.b64encode(b"cipher").decode(),
        "encryption_context":{"purpose":"WILSY_CANDIDATE_ACTIVATION","tenant_id":"tenant-A",
            "candidate_id":"candidate-A","principal_id":"principal-A",
            "challenge_digest":__import__("hashlib").sha3_512(token.encode()).hexdigest(),\n            "authorization_id":"auth-A","authorization_version":"2","sender_policy_id":"sender-A",\n            "sender_policy_version":"4","profile_reference_digest":__import__("hashlib").sha3_512(b"profile-A").hexdigest()},
    }
    outbox=CandidateActivationDeliveryOutbox(current,events,kms_client=kms,key_id=KEY,region_name="af-south-1")
    receipt=outbox.decrypt_for_admitted_worker(outbox_id="HRA-OUTBOX-1",
        tenant_id="tenant-A",worker_id="worker-A",session=Session())
    assert receipt["challenge_token"]==token
    assert receipt["state"]=="IN_FLIGHT"
    assert receipt["outbox_id"]=="HRA-OUTBOX-1"
    lease_query=current.find_one_and_update.call_args.args[0]
    assert lease_query["state"]=="PENDING_DISPATCH"
    assert current.find_one_and_update.call_args.kwargs["return_document"] is True


# ARTIFACT: tests/unit/test_candidate_activation_delivery_outbox.py
# VERSION: v1.0.0-CANDIDATE-ACTIVATION-OUTBOX-TEST
# AUTHORITY BOUNDARY: Synthetic KMS unit tests only.
# FAIL-CLOSED POSTURE: Missing KMS or transaction denies.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
