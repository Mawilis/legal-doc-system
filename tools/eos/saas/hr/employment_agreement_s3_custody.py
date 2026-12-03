"""TITLE: WILSY OS HR23 Versioned Encrypted Pre-Employment Document Custody
VERSION: v1.3.0-HR23-UNCERTAIN-WRITE-RECONCILIATION
AUTHORITY: Provider-level KMS/S3 pre-employment contract draft custody.
EPITOME: Bind exact tenant, FEI, FAG, revision and PDF digest to a versioned
SSE-KMS S3 object, then verify the actual stored bytes and provider metadata.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/employment_agreement_s3_custody.py
COLLABORATION / OWNERSHIP: HR23 source binder, Legal PDF composer, eventual
signer and protected employee portal; separate EOS IAM controls caller.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.3.0-HR23-UNCERTAIN-WRITE-RECONCILIATION requires Object Lock COMPLIANCE default retention in addition to S3 versioning, SSE-KMS and exact readback.\nHISTORICAL CHANGELOG: v1.0.0-HR23-KMS-S3-DRAFT-CUSTODY-PORT introduces fail-closed
S3 versioning/KMS custody with exact data digest, key binding, readback and
no success on failed provider evidence.
COMPLIANCE: AGENTS.md; POPIA section 19.
SECURITY / PRIVACY POSTURE: Protected PDF bytes never logged or exposed in metadata.
TENANT BOUNDARY: Exact pre-authorized identity and document source required.
AUTHORITY BOUNDARY: Draft only. Does not prove signing or employee identity.
FINANCIAL AUTHORITY BOUNDARY: No Finance execution or reserved funds.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime,timezone
from hashlib import sha3_256,sha3_512
import os
import re
from typing import Any

from botocore.exceptions import ClientError,BotoCoreError
import boto3

VERSION="v1.3.0-HR23-UNCERTAIN-WRITE-RECONCILIATION"
_BUCKET=re.compile(r"^[a-z0-9][a-z0-9.-]{1,61}[a-z0-9]$")
_REGION=re.compile(r"^af-south-1$")
_ARN=re.compile(r"^arn:aws:kms:af-south-1:[0-9]{12}:key/[a-fA-F0-9-]{36}$")
_TENANT=re.compile(r"^WILSYTENANT-[A-Z0-9]+$")
_FEI=re.compile(r"^FEI-[A-F0-9]{32}$")
_FAG=re.compile(r"^FAG-[A-F0-9]{32}$")
_DIGEST=re.compile(r"^[a-f0-9]{128}$")
_MAX_PDF=4_000_000


class AgreementDocumentCustodyError(RuntimeError):
    """Stable provider/integrity failure; never include response secrets."""
    def __init__(self,code):
        self.code=code
        super().__init__(code)


@dataclass(frozen=True)
class DraftCustodyEvidence:
    provider: str
    storage_key: str
    object_version_id: str
    tenant_id: str
    instruction_id: str
    dossier_id: str
    dossier_revision: int
    content_sha3_512: str
    byte_length: int
    source_template_sha3_512: str
    encrypted: bool
    executed: bool = False


class VersionedKmsAgreementDraftCustody:
    """Provider adapter; caller supplies verified sources and current IAM."""

    def __init__(self,*,bucket:str,kms_key_arn:str,region:str="af-south-1",
                 client:Any|None=None):
        if (not isinstance(bucket,str) or not _BUCKET.fullmatch(bucket)
            or not isinstance(region,str) or not _REGION.fullmatch(region)
            or not isinstance(kms_key_arn,str) or not _ARN.fullmatch(kms_key_arn)):
            raise AgreementDocumentCustodyError("HR23_DRAFT_CUSTODY_CONFIGURATION_INVALID")
        self.bucket=bucket
        self.kms_key_arn=kms_key_arn
        self.region=region
        self.client=client or boto3.client("s3",region_name=region)

    @classmethod
    def from_environment(cls):
        """Never downgrade encryption or invent the provider configuration."""
        bucket=os.environ.get("WILSY_HR23_AGREEMENT_S3_BUCKET")
        key=os.environ.get("WILSY_HR23_AGREEMENT_KMS_KEY_ARN")
        if not bucket or not key:
            raise AgreementDocumentCustodyError("HR23_DRAFT_CUSTODY_PROVIDER_NOT_CONFIGURED")
        return cls(bucket=bucket,kms_key_arn=key)

    @staticmethod
    def _key(tenant_id,instruction_id,dossier_id,revision):
        return ("preemployment-agreements/v1/t/"+sha3_256(tenant_id.encode()).hexdigest()
                +"/fei/"+instruction_id+"/fag/"+dossier_id
                +"/revision/"+str(revision)+"/draft.pdf")

    def _verify_bucket(self):
        try:
            version=self.client.get_bucket_versioning(Bucket=self.bucket)
        except (ClientError,BotoCoreError) as error:
            raise AgreementDocumentCustodyError("HR23_DRAFT_CUSTODY_VERSIONING_UNAVAILABLE") from error
        if version.get("Status")!="Enabled":
            raise AgreementDocumentCustodyError("HR23_DRAFT_CUSTODY_VERSIONING_REQUIRED")
        try:
            lock=self.client.get_object_lock_configuration(Bucket=self.bucket)
        except (ClientError,BotoCoreError) as error:
            raise AgreementDocumentCustodyError("HR23_DRAFT_CUSTODY_WORM_UNAVAILABLE") from error
        config=lock.get("ObjectLockConfiguration") or {}
        retention=(config.get("Rule") or {}).get("DefaultRetention") or {}
        duration=retention.get("Days", retention.get("Years", 0))
        if (config.get("ObjectLockEnabled")!="Enabled"
            or retention.get("Mode")!="COMPLIANCE"
            or type(duration) is not int or duration<1):
            raise AgreementDocumentCustodyError("HR23_DRAFT_CUSTODY_WORM_REQUIRED")

    def store_draft(self,*,tenant_id:str,instruction_id:str,dossier_id:str,
                    dossier_revision:int,template_sha3_512:str,pdf_bytes:bytes,
                    pdf_sha3_512:str)->DraftCustodyEvidence:
        """Put an immutable version and inspect bytes before claiming custody.

        The source caller must independently verify the approved template,
        current FEI, Finance and employee identity. This adapter only verifies
        storage truth, never authorizes a legal contract.
        """
        if (not isinstance(tenant_id,str) or not _TENANT.fullmatch(tenant_id)
            or not isinstance(instruction_id,str) or not _FEI.fullmatch(instruction_id)
            or not isinstance(dossier_id,str) or not _FAG.fullmatch(dossier_id)
            or type(dossier_revision) is not int or dossier_revision<1
            or not isinstance(template_sha3_512,str) or not _DIGEST.fullmatch(template_sha3_512)
            or not isinstance(pdf_sha3_512,str) or not _DIGEST.fullmatch(pdf_sha3_512)
            or type(pdf_bytes) is not bytes or not pdf_bytes.startswith(b"%PDF-")
            or len(pdf_bytes)>_MAX_PDF or len(pdf_bytes)<100
            or sha3_512(pdf_bytes).hexdigest()!=pdf_sha3_512):
            raise AgreementDocumentCustodyError("HR23_DRAFT_CUSTODY_INTENT_INVALID")
        self._verify_bucket()
        key=self._key(tenant_id,instruction_id,dossier_id,dossier_revision)
        metadata={
            "wilsy-pdf-sha3-512":pdf_sha3_512,
            "wilsy-template-sha3-512":template_sha3_512,
            "wilsy-fei":instruction_id,
            "wilsy-fag":dossier_id,
            "wilsy-revision":str(dossier_revision),
            "wilsy-tenant-sha3-256":sha3_256(tenant_id.encode()).hexdigest(),
        }
        try:
            write=self.client.put_object(
                Bucket=self.bucket,Key=key,Body=pdf_bytes,
                ContentType="application/pdf",ServerSideEncryption="aws:kms",
                SSEKMSKeyId=self.kms_key_arn,Metadata=metadata,
                IfNoneMatch="*",
            )
        except (ClientError,BotoCoreError) as error:
            raise AgreementDocumentCustodyError("HR23_DRAFT_CUSTODY_WRITE_FAILED") from error
        version=write.get("VersionId")
        if not isinstance(version,str) or not version:
            raise AgreementDocumentCustodyError("HR23_DRAFT_CUSTODY_OBJECT_VERSION_REQUIRED")
        evidence=DraftCustodyEvidence(
            provider="aws_s3",storage_key=key,object_version_id=version,
            tenant_id=tenant_id,instruction_id=instruction_id,
            dossier_id=dossier_id,dossier_revision=dossier_revision,
            content_sha3_512=pdf_sha3_512,byte_length=len(pdf_bytes),
            source_template_sha3_512=template_sha3_512,encrypted=True,
        )
        self.verify_readback(evidence)
        return evidence

    def verify_readback(self,evidence:DraftCustodyEvidence)->None:
        """Exact S3 version + SSE-KMS key + content hash, not ETag alone."""
        if (not isinstance(evidence,DraftCustodyEvidence)
            or evidence.provider!="aws_s3" or not evidence.encrypted
            or evidence.executed is not False
            or evidence.storage_key!=self._key(
                evidence.tenant_id,evidence.instruction_id,evidence.dossier_id,
                evidence.dossier_revision)):
            raise AgreementDocumentCustodyError("HR23_DRAFT_CUSTODY_EVIDENCE_SCOPE_INVALID")
        try:
            response=self.client.get_object(
                Bucket=self.bucket,Key=evidence.storage_key,
                VersionId=evidence.object_version_id,
            )
            body=response.get("Body")
            if body is None or not hasattr(body,"read"):
                raise AgreementDocumentCustodyError("HR23_DRAFT_CUSTODY_BODY_MISSING")
            blob=body.read(_MAX_PDF+1)
        except (ClientError,BotoCoreError) as error:
            raise AgreementDocumentCustodyError("HR23_DRAFT_CUSTODY_READ_FAILED") from error
        # Bucket defaults are policy, not proof that this exact object version
        # received retention. Inspect the version directly before accepting custody.
        try:
            retention=self.client.get_object_retention(
                Bucket=self.bucket,Key=evidence.storage_key,
                VersionId=evidence.object_version_id,
            ).get("Retention") or {}
        except (ClientError,BotoCoreError) as error:
            raise AgreementDocumentCustodyError("HR23_DRAFT_CUSTODY_RETENTION_READ_FAILED") from error
        until=retention.get("RetainUntilDate")
        if (retention.get("Mode")!="COMPLIANCE"
            or not isinstance(until,datetime)
            or until.tzinfo is None
            or until.astimezone(timezone.utc)<=datetime.now(timezone.utc)):
            raise AgreementDocumentCustodyError("HR23_DRAFT_CUSTODY_VERSION_RETENTION_INVALID")
        fields=response.get("Metadata") or {}
        if (response.get("VersionId")!=evidence.object_version_id
            or response.get("ContentLength")!=evidence.byte_length
            or response.get("ContentType")!="application/pdf"
            or response.get("ServerSideEncryption")!="aws:kms"
            or response.get("SSEKMSKeyId")!=self.kms_key_arn
            or fields.get("wilsy-pdf-sha3-512")!=evidence.content_sha3_512
            or fields.get("wilsy-template-sha3-512")!=evidence.source_template_sha3_512
            or fields.get("wilsy-fei")!=evidence.instruction_id
            or fields.get("wilsy-fag")!=evidence.dossier_id
            or fields.get("wilsy-revision")!=str(evidence.dossier_revision)
            or fields.get("wilsy-tenant-sha3-256")!=
                sha3_256(evidence.tenant_id.encode()).hexdigest()
            or not isinstance(blob,bytes) or len(blob)!=evidence.byte_length
            or sha3_512(blob).hexdigest()!=evidence.content_sha3_512):
            raise AgreementDocumentCustodyError("HR23_DRAFT_CUSTODY_READBACK_MISMATCH")


    def reconcile_uncertain_write(self,*,tenant_id:str,instruction_id:str,
                                  dossier_id:str,dossier_revision:int,
                                  template_sha3_512:str,pdf_bytes:bytes,
                                  pdf_sha3_512:str)->DraftCustodyEvidence:
        """Recover an uncertain S3 put without issuing a second document.

        This method does not make a new write. Multiple versions, delete
        markers or truncated listings require human/provider reconciliation.
        It checks full WORM retention, SSE-KMS metadata and stored bytes.
        """
        if (type(pdf_bytes) is not bytes or len(pdf_bytes)<100
            or len(pdf_bytes)>_MAX_PDF or not pdf_bytes.startswith(b"%PDF-")
            or not isinstance(pdf_sha3_512,str)
            or not _DIGEST.fullmatch(pdf_sha3_512)
            or sha3_512(pdf_bytes).hexdigest()!=pdf_sha3_512
            or not isinstance(template_sha3_512,str)
            or not _DIGEST.fullmatch(template_sha3_512)
            or not isinstance(tenant_id,str) or not _TENANT.fullmatch(tenant_id)
            or not isinstance(instruction_id,str) or not _FEI.fullmatch(instruction_id)
            or not isinstance(dossier_id,str) or not _FAG.fullmatch(dossier_id)
            or type(dossier_revision) is not int or dossier_revision<1):
            raise AgreementDocumentCustodyError("HR23_DRAFT_CUSTODY_INTENT_INVALID")
        self._verify_bucket()
        key=self._key(tenant_id,instruction_id,dossier_id,dossier_revision)
        try:
            listing=self.client.list_object_versions(
                Bucket=self.bucket,Prefix=key,MaxKeys=3,
            )
        except (ClientError,BotoCoreError) as error:
            raise AgreementDocumentCustodyError(
                "HR23_DRAFT_CUSTODY_RECONCILIATION_UNAVAILABLE"
            ) from error
        versions=[v for v in (listing.get("Versions") or [])
                  if v.get("Key")==key]
        markers=[m for m in (listing.get("DeleteMarkers") or [])
                 if m.get("Key")==key]
        if (listing.get("IsTruncated") is not False
            or markers or len(versions)!=1
            or not isinstance(versions[0].get("VersionId"),str)
            or not versions[0]["VersionId"]):
            raise AgreementDocumentCustodyError(
                "HR23_DRAFT_CUSTODY_RECONCILIATION_REQUIRED"
            )
        evidence=DraftCustodyEvidence(
            provider="aws_s3",storage_key=key,
            object_version_id=versions[0]["VersionId"],
            tenant_id=tenant_id,instruction_id=instruction_id,
            dossier_id=dossier_id,dossier_revision=dossier_revision,
            content_sha3_512=pdf_sha3_512,byte_length=len(pdf_bytes),
            source_template_sha3_512=template_sha3_512,encrypted=True,
        )
        self.verify_readback(evidence)
        return evidence


__all__=["VERSION","DraftCustodyEvidence","AgreementDocumentCustodyError",
         "VersionedKmsAgreementDraftCustody"]

# ARTIFACT: tools/eos/saas/hr/employment_agreement_s3_custody.py
# VERSION: v1.3.0-HR23-UNCERTAIN-WRITE-RECONCILIATION
# AUTHORITY BOUNDARY: Versioned encrypted PDF draft; never a signature.
# TENANT POSTURE: Exact FEI + FAG + tenant + revision identity.
# FAIL-CLOSED POSTURE: Provider key/version/digest/metadata mismatch denied.
# FINANCIAL EXECUTION AUTHORITY: No payroll, settlement or reserve.
# END OF WILSY OS SOVEREIGN ARTIFACT
