"""TITLE: WILSY HR23 Immutable Encrypted S3 Draft Custody Certification
VERSION: v1.0.0-HR23-WORM-KMS-READBACK-CERT
AUTHORITY: Synthetic provider responses, no real protected PDF or AWS calls.
EPITOME: Fail closed on missing S3 Object Lock, encryption, version, content
fingerprint, tenant/FEI/FAG identity or provider readback.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr23_agreement_s3_draft_custody.py
COLLABORATION / OWNERSHIP: HR23 employment agreement draft composer and S3 custody.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.0.0-HR23-WORM-KMS-READBACK-CERT tests storage with synthetic boto
adapter and mandatory provider-level version/WORM/KMS/source verification.
COMPLIANCE: AGENTS.md; POPIA section 19.
SECURITY / PRIVACY POSTURE: Synthetic PDF bytes and KMS key only.
TENANT BOUNDARY: Exact tenant, FEI, FAG, revision identity.
AUTHORITY BOUNDARY: Custody evidence does not imply signature or admission.
FINANCIAL AUTHORITY BOUNDARY: No Finance operation.
"""
from __future__ import annotations

from hashlib import sha3_512
from datetime import datetime,timedelta,timezone
from io import BytesIO
import pytest

from tools.eos.saas.hr.employment_agreement_s3_custody import (
    VersionedKmsAgreementDraftCustody as Store,
    AgreementDocumentCustodyError,
)

TENANT="WILSYTENANT-4CD2FZ4O"
FEI="FEI-"+"A"*32
FAG="FAG-"+"B"*32
KMS="arn:aws:kms:af-south-1:123456789012:key/11111111-2222-3333-4444-555555555555"
PDF=b"%PDF-1.4\n"+b"synthetic unexecuted protected draft only\n"*5+b"%%EOF"
HASH=sha3_512(PDF).hexdigest()
TEMPLATE="f"*128


class S3:
    def __init__(self):
        self.versioned=True
        self.worm=True
        self.metadata={}
        self.bytes=None
        self.version="version-abc-001"
        self.encryption="aws:kms"
        self.key=KMS
        self.retention_mode="COMPLIANCE"
        self.retention_until=datetime.now(timezone.utc)+timedelta(days=7)
    def get_bucket_versioning(self,*,Bucket):
        return {"Status":"Enabled" if self.versioned else "Suspended"}
    def get_object_lock_configuration(self,*,Bucket):
        return {"ObjectLockConfiguration":{
            "ObjectLockEnabled":"Enabled" if self.worm else "Disabled",
            "Rule":{"DefaultRetention":{"Mode":"COMPLIANCE","Days":7}},
        }}
    def put_object(self,**kwargs):
        assert kwargs["ServerSideEncryption"]=="aws:kms"
        assert kwargs["SSEKMSKeyId"]==KMS
        assert kwargs["IfNoneMatch"]=="*"
        self.metadata=kwargs["Metadata"]
        self.bytes=kwargs["Body"]
        self.put=kwargs
        return {"VersionId":self.version}
    def get_object_retention(self,**kwargs):
        assert kwargs["VersionId"]==self.version
        assert kwargs["Key"]==self.put["Key"]
        return {"Retention":{"Mode":self.retention_mode,
                             "RetainUntilDate":self.retention_until}}
    def get_object(self,**kwargs):
        assert kwargs["VersionId"]==self.version
        assert kwargs["Key"]==self.put["Key"]
        return {
            "VersionId":self.version,
            "ContentLength":len(self.bytes),
            "ContentType":"application/pdf",
            "ServerSideEncryption":self.encryption,
            "SSEKMSKeyId":self.key,
            "Metadata":self.metadata,
            "Body":BytesIO(self.bytes),
        }


def request(adapter):
    return adapter.store_draft(
        tenant_id=TENANT,instruction_id=FEI,dossier_id=FAG,
        dossier_revision=2,template_sha3_512=TEMPLATE,
        pdf_bytes=PDF,pdf_sha3_512=HASH,
    )


def test_sse_kms_worm_version_and_exact_pdf_readback():
    remote=S3()
    adapter=Store(bucket="wilsy-contract-test-bucket",kms_key_arn=KMS,
                  client=remote)
    evidence=request(adapter)
    assert evidence.encrypted is True
    assert evidence.executed is False
    assert evidence.content_sha3_512==HASH
    assert evidence.byte_length==len(PDF)
    assert evidence.object_version_id=="version-abc-001"
    assert evidence.storage_key.startswith("preemployment-agreements/v1/t/")
    assert TENANT not in evidence.storage_key
    assert adapter.verify_readback(evidence) is None


@pytest.mark.parametrize("field,value,code",[
    ("versioned",False,"HR23_DRAFT_CUSTODY_VERSIONING_REQUIRED"),
    ("worm",False,"HR23_DRAFT_CUSTODY_WORM_REQUIRED"),
])
def test_missing_immutable_storage_prevents_write(field,value,code):
    remote=S3();setattr(remote,field,value)
    adapter=Store(bucket="wilsy-contract-test-bucket",kms_key_arn=KMS,
                  client=remote)
    with pytest.raises(AgreementDocumentCustodyError,match=code):
        request(adapter)
    assert remote.bytes is None


@pytest.mark.parametrize("field,value",[
    ("encryption","AES256"),
    ("key","arn:aws:kms:af-south-1:123456789012:key/99999999-2222-3333-4444-555555555555"),
])
def test_provider_encryption_mismatch_denied(field,value):
    remote=S3();setattr(remote,field,value)
    adapter=Store(bucket="wilsy-contract-test-bucket",kms_key_arn=KMS,
                  client=remote)
    with pytest.raises(AgreementDocumentCustodyError,
                       match="HR23_DRAFT_CUSTODY_READBACK_MISMATCH"):
        request(adapter)


@pytest.mark.parametrize("field,value",[
    ("retention_mode","GOVERNANCE"),
    ("retention_mode",""),
    ("retention_until",datetime.now(timezone.utc)-timedelta(days=1)),
])
def test_object_version_without_current_compliance_retention_denied(field,value):
    remote=S3()
    setattr(remote,field,value)
    adapter=Store(bucket="wilsy-contract-test-bucket",kms_key_arn=KMS,
                  client=remote)
    with pytest.raises(AgreementDocumentCustodyError,
                       match="HR23_DRAFT_CUSTODY_VERSION_RETENTION_INVALID"):
        request(adapter)


def test_version_retention_provider_read_failure_denied():
    from botocore.exceptions import ClientError
    class BrokenRetention(S3):
        def get_object_retention(self,**kwargs):
            raise ClientError({"Error":{"Code":"AccessDenied","Message":"denied"}},
                              "GetObjectRetention")
    remote=BrokenRetention()
    adapter=Store(bucket="wilsy-contract-test-bucket",kms_key_arn=KMS,client=remote)
    with pytest.raises(AgreementDocumentCustodyError,
                       match="HR23_DRAFT_CUSTODY_RETENTION_READ_FAILED"):
        request(adapter)


def test_storage_digest_and_source_identity_denied():
    remote=S3()
    adapter=Store(bucket="wilsy-contract-test-bucket",kms_key_arn=KMS,
                  client=remote)
    with pytest.raises(AgreementDocumentCustodyError,
                       match="HR23_DRAFT_CUSTODY_INTENT_INVALID"):
        adapter.store_draft(
            tenant_id="WRONG-TENANT",instruction_id=FEI,dossier_id=FAG,
            dossier_revision=2,template_sha3_512=TEMPLATE,
            pdf_bytes=PDF,pdf_sha3_512=HASH,
        )
    with pytest.raises(AgreementDocumentCustodyError,
                       match="HR23_DRAFT_CUSTODY_INTENT_INVALID"):
        adapter.store_draft(
            tenant_id=TENANT,instruction_id=FEI,dossier_id=FAG,
            dossier_revision=2,template_sha3_512=TEMPLATE,
            pdf_bytes=PDF,pdf_sha3_512="0"*128,
        )
    assert remote.bytes is None


def test_uncertain_write_recovers_exact_existing_object_without_second_put():
    class RecoveringS3(S3):
        def list_object_versions(self,**kwargs):
            assert kwargs["MaxKeys"]==3
            return {"Versions":[{"Key":self.put["Key"],
                                 "VersionId":self.version}],
                    "DeleteMarkers":[],"IsTruncated":False}
        def put_object(self,**kwargs):
            assert not getattr(self,"stored",False), "duplicate S3 write"
            self.stored=True
            return super().put_object(**kwargs)
    remote=RecoveringS3()
    adapter=Store(bucket="wilsy-contract-test-bucket",kms_key_arn=KMS,
                  client=remote)
    original=request(adapter)
    recovered=adapter.reconcile_uncertain_write(
        tenant_id=TENANT,instruction_id=FEI,dossier_id=FAG,
        dossier_revision=2,template_sha3_512=TEMPLATE,
        pdf_bytes=PDF,pdf_sha3_512=HASH,
    )
    assert recovered==original
    assert remote.stored is True


@pytest.mark.parametrize("versions,markers,truncated",[
    ([],[],False),
    ([{"VersionId":"one"},{"VersionId":"two"}],[],False),
    ([{"VersionId":"one"}],[{"VersionId":"marker"}],False),
    ([{"VersionId":"one"}],[],True),
])
def test_uncertain_write_denies_ambiguous_storage(versions,markers,truncated):
    class AmbiguousS3(S3):
        def list_object_versions(self,**kwargs):
            key=self.put["Key"]
            return {
                "Versions":[{"Key":key,**v} for v in versions],
                "DeleteMarkers":[{"Key":key,**m} for m in markers],
                "IsTruncated":truncated,
            }
    remote=AmbiguousS3()
    adapter=Store(bucket="wilsy-contract-test-bucket",kms_key_arn=KMS,
                  client=remote)
    request(adapter)
    with pytest.raises(AgreementDocumentCustodyError,
                       match="HR23_DRAFT_CUSTODY_RECONCILIATION_REQUIRED"):
        adapter.reconcile_uncertain_write(
            tenant_id=TENANT,instruction_id=FEI,dossier_id=FAG,
            dossier_revision=2,template_sha3_512=TEMPLATE,
            pdf_bytes=PDF,pdf_sha3_512=HASH,
        )


# ARTIFACT: tests/unit/test_hr23_agreement_s3_draft_custody.py
# VERSION: v1.0.0-HR23-WORM-KMS-READBACK-CERT
# AUTHORITY BOUNDARY: Synthetic encrypted draft storage, never signed.
# TENANT POSTURE: Exact source/custody identity validated.
# FAIL-CLOSED POSTURE: Wrong provider configuration or bytes deny.
# FINANCIAL EXECUTION AUTHORITY: No funds movement or settlement.
# END OF WILSY OS SOVEREIGN ARTIFACT
