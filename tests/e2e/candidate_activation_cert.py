"""TITLE: Disposable candidate external provider boundary
VERSION: v1.0.0-DISPOSABLE-ACTIVATION
AUTHORITY: Authenticated browser test runner only.
EPITOME: Substitute only external key transport and breach intelligence, never authorization or MFA.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/e2e/candidate_activation_cert.py
COLLABORATION / OWNERSHIP: Interview Playwright suite, test EOS process, disposable issuer fixture.
CERTIFICATION / UPDATE DATE: 2026-12-15
CHANGELOG: v1.0.0-DISPOSABLE-ACTIVATION uses private AES-GCM and isolated challenge collection.
COMPLIANCE: POPIA section 19, GDPR Article 32.
SECURITY / PRIVACY POSTURE: Test-only encrypted custody. No AWS calls or delivery acknowledgements.
TENANT BOUNDARY: UUID browser database and loopback only. No durable targets.
AUTHORITY BOUNDARY: Real EOS admission, password policy, TOTP, session issuance and consent.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
import json
import os
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from pymongo import MongoClient
from tools.eos.saas.hr.candidate_activation_delivery_outbox import CandidateActivationDeliveryOutbox

STATE_PATH = Path(os.environ["BROWSER_CERT_STATE"])
STATE = json.loads(STATE_PATH.read_text())
URI = os.environ["BROWSER_CERT_MONGO_URI"]
TARGET = urlsplit(URI)
TENANT = STATE["tenant_id"]
if (os.getenv("WILSY_ENGINEERING_TEST_MODE") != "isolated" or os.getenv("WILSY_ENV") != "test"
    or os.getenv("WILSY_CERT_INTERVIEW_ISSUER") != "1" or os.getenv("MONGODB_URI") != URI
    or TARGET.hostname != "127.0.0.1" or TARGET.port in (27017,27021)
    or not re.fullmatch(r"wilsy_l8_8m_r3_engineering_[a-f0-9]{20,32}", STATE["database_name"])
    or TARGET.path != "/"+STATE["database_name"] or STATE_PATH.is_symlink()
    or not re.fullmatch(r"browser-tenant-[a-f0-9]{32}",TENANT)):
    raise RuntimeError("DISPOSABLE_INTERVIEW_SCOPE_DENIED")

KEY = AESGCM((STATE_PATH.parent/"interview-cert.key").read_bytes())
KEY_ID = "arn:aws:kms:af-south-1:000000000000:key/disposable-test-only"


class _LocalCipher:
    """Exercise the production encryption-context contract with a run-private key."""
    def encrypt(self, *, KeyId, Plaintext, EncryptionContext):
        nonce = os.urandom(12)
        aad = json.dumps([KeyId, EncryptionContext],sort_keys=True).encode()
        return {"KeyId":KeyId,"CiphertextBlob":nonce+KEY.encrypt(nonce,Plaintext,aad)}

    def decrypt(self, *, KeyId, CiphertextBlob, EncryptionContext):
        aad = json.dumps([KeyId, EncryptionContext],sort_keys=True).encode()
        return {"KeyId":KeyId,"Plaintext":KEY.decrypt(CiphertextBlob[:12],CiphertextBlob[12:],aad)}


class _IsolatedOutbox(CandidateActivationDeliveryOutbox):
    def __init__(self, current, events):
        super().__init__(current,events,kms_client=_LocalCipher(),key_id=KEY_ID,region_name="af-south-1")


class _BreachCorpus:
    def is_blocked(self, candidate):
        return candidate in {"password","compromised-test-password"}


def _collect_challenge():
    """Transfer one leased test intent to the private browser pipe, without claiming delivery."""
    candidate = STATE["engineering_departments"]["hiring_candidates"][0]
    with MongoClient(URI,serverSelectionTimeoutMS=5000,tz_aware=True) as client:
        db = client.get_database()
        outbox = _IsolatedOutbox(db[_IsolatedOutbox.COLLECTION],db[_IsolatedOutbox.EVENTS])
        with client.start_session() as session, session.start_transaction():
            claim = outbox.decrypt_for_admitted_worker(tenant_id=TENANT,outbox_id=sys.stdin.read(),
                worker_id="synthetic-interview-worker",session=session)
            if claim["candidate_id"] != candidate or claim["principal_id"] != "cert-"+TENANT:
                raise RuntimeError("DISPOSABLE_ACTIVATION_SUBJECT_INVALID")
        sys.stdout.write(claim["challenge_token"])


if __name__ == "__main__":
    _collect_challenge()
else:
    from tools.eos.api import candidate_principal_activation_router as activation, server
    from tools.eos.auth.global_principal_mfa_kms_envelope import AwsKmsGlobalMfaEnvelope

    def _envelope():
        return AwsKmsGlobalMfaEnvelope(client=_LocalCipher(),key_id=KEY_ID,region_name="af-south-1")

    os.environ["WILSY_PRINCIPAL_INITIAL_STATUS_AUTHORITY"] = json.dumps({
        "principal_id":"cert-"+TENANT,"initial_status":"SUSPENDED"})
    server.build_global_mfa_kms_envelope_from_environment = _envelope
    activation._mfa_kms = _envelope
    activation.CandidateActivationDeliveryOutbox = _IsolatedOutbox
    activation.PwnedPasswordBlocklistChecker = _BreachCorpus
    app = server.app

# ARTIFACT: tests/e2e/candidate_activation_cert.py
# VERSION: v1.0.0-DISPOSABLE-ACTIVATION
# AUTHORITY BOUNDARY: Test external provider edges only.
# TENANT POSTURE: Isolated test tenant.
# FAIL-CLOSED POSTURE: Unknown database or target denies composition.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
