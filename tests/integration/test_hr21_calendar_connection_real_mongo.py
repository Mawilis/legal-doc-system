"""TITLE: WILSY HR21 Calendar Connection KMS and Mongo Certification.
VERSION: v1.0.1-HR21-OAUTH-ONE-TIME-TOKEN-ADMISSION-CERT
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Test single-use OAuth state, exact tenant isolation, encrypted token
    custody, scope admission and revoked worker access using majority Mongo.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_hr21_calendar_connection_real_mongo.py
COLLABORATION / OWNERSHIP: interview_calendar_connection_registry and HR19 CI.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.0.1-HR21-OAUTH-ONE-TIME-TOKEN-ADMISSION-CERT requires consumed state on encrypted token attachment and rejects reuse even for a different connected calendar.\nHISTORICAL CHANGELOG: v1.0.0-HR21-OAUTH-STATE-REVOCATION-CONTRACT certifies protected
    connection boundaries with synthetic in-process KMS, never real credentials.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic bearer credentials; no external network.
TENANT BOUNDARY: Exact-tenant state and key-scoped decrypt.
AUTHORITY BOUNDARY: Caller IAM and actual provider exchange separately required.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations
from datetime import datetime,timedelta,timezone
from hashlib import sha3_512
import os
import uuid
import pytest
from pymongo import MongoClient
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern
from tools.eos.saas.hr.interview_calendar_connection_registry import (
    InterviewCalendarConnectionRegistry,CalendarConnectionError,
    CalendarConnectionConflict,PENDING_COLLECTION,CONNECTION_COLLECTION,
    AUDIT_COLLECTION,
)

URI=os.getenv("HIRING_TEST_MONGODB_URI")
pytestmark=pytest.mark.skipif(not URI,reason="HIRING_TEST_MONGODB_URI not configured")


class SyntheticKMS:
    """Preserve original bytes only in test memory, requiring exact context."""
    def __init__(self):
        self.data={}
        self.seen=[]
    def encrypt(self,*,KeyId,Plaintext,EncryptionContext):
        assert KeyId=="alias/hr21-synthetic"
        assert "TENANT-1" not in str(EncryptionContext)
        ciphertext=("cipher-"+uuid.uuid4().hex).encode()
        self.data[ciphertext]=(Plaintext,dict(EncryptionContext))
        self.seen.append(dict(EncryptionContext))
        return {"CiphertextBlob":ciphertext}
    def decrypt(self,*,CiphertextBlob,EncryptionContext):
        value,prior=self.data[CiphertextBlob]
        if prior!=EncryptionContext:
            raise ValueError("synthetic KMS context mismatch")
        return {"Plaintext":value}


def test_calendar_connection_state_kms_scopes_and_revoke_real_mongo():
    client=MongoClient(URI,serverSelectionTimeoutMS=5000)
    db=client["hr21_calendar_"+uuid.uuid4().hex]
    kms=SyntheticKMS()
    try:
        assert client.admin.command("hello").get("setName")
        options={"write_concern":WriteConcern(w="majority",j=True),
                 "read_concern":ReadConcern("majority")}
        pending=db.get_collection(PENDING_COLLECTION,**options)
        connections=db.get_collection(CONNECTION_COLLECTION,**options)
        audit=db.get_collection(AUDIT_COLLECTION,**options)
        InterviewCalendarConnectionRegistry.ensure_indexes(pending,connections,audit)
        registry=InterviewCalendarConnectionRegistry(
            pending=pending,connections=connections,events=audit,
            kms_client=kms,kms_key_id="alias/hr21-synthetic")
        def tx(fn):
            with client.start_session() as session:
                return session.with_transaction(fn,read_concern=ReadConcern("snapshot"),
                    write_concern=WriteConcern(w="majority",j=True),
                    read_preference=ReadPreference.PRIMARY)
        scopes=registry.required_scopes("GOOGLE")
        start=tx(lambda s:registry.begin(
            tenant_id="TENANT-1",principal_id="principal-1",provider="GOOGLE",
            redirect_uri="https://wilsy.invalid/oauth/callback",session=s))
        assert len(start["state"])>=40
        assert start["scopes"]==scopes
        assert pending.count_documents({"tenant_id":"TENANT-1","state":start["state"]})==0
        with pytest.raises(CalendarConnectionConflict):
            tx(lambda s:registry.consume_state(
                tenant_id="TENANT-2",principal_id="principal-1",provider="GOOGLE",
                redirect_uri="https://wilsy.invalid/oauth/callback",
                state=start["state"],session=s))
        with pytest.raises(CalendarConnectionConflict):
            tx(lambda s:registry.consume_state(
                tenant_id="TENANT-1",principal_id="intruder",provider="GOOGLE",
                redirect_uri="https://wilsy.invalid/oauth/callback",
                state=start["state"],session=s))
        tx(lambda s:registry.consume_state(
            tenant_id="TENANT-1",principal_id="principal-1",provider="GOOGLE",
            redirect_uri="https://wilsy.invalid/oauth/callback",
            state=start["state"],session=s))
        with pytest.raises(CalendarConnectionConflict):
            tx(lambda s:registry.consume_state(
                tenant_id="TENANT-1",principal_id="principal-1",provider="GOOGLE",
                redirect_uri="https://wilsy.invalid/oauth/callback",
                state=start["state"],session=s))
        with pytest.raises(CalendarConnectionError,match="SCOPES_MISSING"):
            tx(lambda s:registry.attach(
                tenant_id="TENANT-1",principal_id="principal-1",provider="GOOGLE",
                calendar_id="primary",oauth_state=start["state"],granted_scopes=["read-only"],
                refresh_token="secret-refresh",access_token="secret-access",
                access_expires_at=datetime.now(timezone.utc)+timedelta(minutes=30),
                session=s))
        connected=tx(lambda s:registry.attach(
            tenant_id="TENANT-1",principal_id="principal-1",provider="GOOGLE",
            calendar_id="primary",oauth_state=start["state"],granted_scopes=scopes,
            refresh_token="secret-refresh",access_token="secret-access",
            access_expires_at=datetime.now(timezone.utc)+timedelta(minutes=30),
            session=s))
        identifier=connected["connection_id"]
        with pytest.raises(CalendarConnectionConflict,match="REPLAYED"):
            tx(lambda s:registry.attach(
                tenant_id="TENANT-1",principal_id="principal-1",provider="GOOGLE",
                calendar_id="secondary",oauth_state=start["state"],granted_scopes=scopes,
                refresh_token="other-refresh",access_token="other-access",
                access_expires_at=datetime.now(timezone.utc)+timedelta(minutes=30),
                session=s))
        assert connected["status"]=="ACTIVE"
        assert "access_token" not in connected
        assert "refresh_token" not in connected
        db_row=connections.find_one({"tenant_id":"TENANT-1","connection_id":identifier})
        assert b"secret-" not in bytes(db_row["ciphertext"])
        assert "secret-" not in str(db_row)
        assert "secret-" not in str(audit.find_one({"tenant_id":"TENANT-1"}))
        assert audit.count_documents({"tenant_id":"TENANT-1"})==1
        with pytest.raises(CalendarConnectionError,match="NOT_FOUND"):
            tx(lambda s:registry.read(
                tenant_id="TENANT-2",connection_id=identifier,session=s))
        credentials=tx(lambda s:registry.credentials_for_worker(
            tenant_id="TENANT-1",connection_id=identifier,
            expected_revision=1,session=s))
        assert credentials=={"refresh_token":"secret-refresh","access_token":"secret-access"}
        revoked=tx(lambda s:registry.revoke(
            tenant_id="TENANT-1",connection_id=identifier,
            principal_id="principal-1",expected_revision=1,session=s))
        assert revoked["status"]=="REVOKED" and revoked["revision"]==2
        assert audit.count_documents({"tenant_id":"TENANT-1"})==2
        with pytest.raises(CalendarConnectionConflict,match="INACTIVE_OR_STALE"):
            tx(lambda s:registry.credentials_for_worker(
                tenant_id="TENANT-1",connection_id=identifier,
                expected_revision=1,session=s))
    finally:
        client.drop_database(db.name)
        client.close()


# ARTIFACT: tests/integration/test_hr21_calendar_connection_real_mongo.py
# VERSION: v1.0.1-HR21-OAUTH-ONE-TIME-TOKEN-ADMISSION-CERT
# AUTHORITY BOUNDARY: Synthetic KMS/Mongo checks only; no OAuth or real tenant.
# TENANT POSTURE: Cross-tenant read and one-use callback rejected.
# FAIL-CLOSED POSTURE: Revoked and unscoped credentials cannot be admitted.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
