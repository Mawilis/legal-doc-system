"""
TITLE: HR20 Production Candidate Evidence AWS Readiness Unit Certification
VERSION: v1.1.0-HR20-CANONICAL-ARN-CERT
AUTHORITY: WILSY OS Platform Engineering
EPITOME: Exact-account, bucket, KMS identity and policy read-only metadata checks.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr20_candidate_evidence_preflight.py
COLLABORATION / OWNERSHIP: scripts/hr20_candidate_evidence_preflight.py; production CloudFormation template.
CERTIFICATION / UPDATE DATE: 2026-12-01
CHANGELOG: v1.1.0-HR20-CANONICAL-ARN-CERT enforces KMS ARN configuration matching the S3 HeadObject identity contract and rejects alias-only runtime binding.
HISTORICAL CHANGELOG: v1.0.1-HR20-ALIAS-MISMATCH-ASSERTION aligns the incorrect-key fixture with the observed SSE-KMS mismatch failure without reducing the deny boundary.
HISTORICAL CHANGELOG: v1.0.0-HR20-RESOURCE-PREFLIGHT-CERTIFICATION asserts fail-closed AWS evidence storage metadata without network mutation.
COMPLIANCE: POPIA section 19, GDPR Article 32.
SECURITY / PRIVACY POSTURE: Mocked AWS, no live credentials or applicant data.
TENANT BOUNDARY: Never accesses tenant records.
AUTHORITY BOUNDARY: Tests source metadata checks, not permission to deploy or actual custody.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
import importlib.util
import json
from pathlib import Path
from unittest.mock import patch


SOURCE = Path(__file__).resolve().parents[2] / "scripts" / "hr20_candidate_evidence_preflight.py"
spec = importlib.util.spec_from_file_location("hr20_candidate_evidence_preflight", SOURCE)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def _config():
    return {
        "WILSY_HR_CANDIDATE_EVIDENCE_S3_BUCKET": module.EXPECTED_BUCKET,
        "WILSY_HR_CANDIDATE_EVIDENCE_S3_REGION": module.REGION,
        "WILSY_HR_CANDIDATE_EVIDENCE_S3_KMS_KEY_ID": f"arn:aws:kms:{module.REGION}:{module.ACCOUNT}:key/exact",
    }


class _Client:
    def __init__(self, service, *, mismatched_key=False, tls_deny=True):
        self.service = service
        self.mismatched_key = mismatched_key
        self.tls_deny = tls_deny

    def get_caller_identity(self):
        return {"Account": module.ACCOUNT, "Arn": "arn:aws:sts::121014832643:assumed-role/evidence-task/mock"}

    def get_bucket_location(self, **kwargs):
        assert kwargs["Bucket"] == module.EXPECTED_BUCKET
        return {"LocationConstraint": module.REGION}

    def get_bucket_versioning(self, **kwargs):
        return {"Status": "Enabled"}

    def get_public_access_block(self, **kwargs):
        return {"PublicAccessBlockConfiguration": {
            "BlockPublicAcls": True, "BlockPublicPolicy": True,
            "IgnorePublicAcls": True, "RestrictPublicBuckets": True,
        }}

    def get_bucket_encryption(self, **kwargs):
        return {"ServerSideEncryptionConfiguration": {"Rules": [{
            "ApplyServerSideEncryptionByDefault": {
                "SSEAlgorithm": "aws:kms",
                "KMSMasterKeyID": f"arn:aws:kms:{module.REGION}:{module.ACCOUNT}:key/exact",
            }
        }]}}

    def describe_key(self, **kwargs):
        key_id = kwargs["KeyId"]
        if self.mismatched_key and key_id == module.EXPECTED_ALIAS:
            key = "different"
        else:
            key = "exact"
        return {"KeyMetadata": {
            "KeyId": key,
            "KeyManager": "CUSTOMER",
            "KeyState": "Enabled",
            "Arn": f"arn:aws:kms:{module.REGION}:{module.ACCOUNT}:key/{key}",
        }}

    def get_bucket_policy(self, **kwargs):
        statement = {
            "Effect": "Deny" if self.tls_deny else "Allow",
            "Action": "s3:*",
            "Condition": {"Bool": {"aws:SecureTransport": "false"}},
        }
        return {"Policy": json.dumps({"Statement": [statement]})}


class _Session:
    def __init__(self, *, mismatched_key=False, tls_deny=True):
        self.mismatched_key = mismatched_key
        self.tls_deny = tls_deny

    def client(self, service):
        return _Client(service, mismatched_key=self.mismatched_key, tls_deny=self.tls_deny)


def test_missing_eos_config_blocks_before_boto3(capsys):
    with patch.object(module, "config", return_value={key: "" for key in module.CONFIG_KEYS}):
        with patch.object(module.boto3, "Session", side_effect=AssertionError("No AWS calls permitted")):
            assert module.main() == 2
    assert "Missing EOS configuration keys" in capsys.readouterr().out


def test_alias_only_runtime_kms_configuration_is_denied_before_aws():
    values = _config()
    values["WILSY_HR_CANDIDATE_EVIDENCE_S3_KMS_KEY_ID"] = module.EXPECTED_ALIAS
    with patch.object(module, "config", return_value=values):
        with patch.object(module.boto3, "Session", side_effect=AssertionError("No AWS calls permitted")):
            assert module.main() == 2


def test_wrong_bucket_fails_before_cloud_access():
    values = _config()
    values["WILSY_HR_CANDIDATE_EVIDENCE_S3_BUCKET"] = "some-other-hr-bucket"
    with patch.object(module, "config", return_value=values):
        with patch.object(module.boto3, "Session", side_effect=AssertionError("No AWS calls permitted")):
            assert module.main() == 2


def test_correct_exact_metadata_is_not_custody_certification(capsys):
    with patch.object(module, "config", return_value=_config()):
        with patch.object(module.boto3, "Session", return_value=_Session()):
            assert module.main() == 0
    output = capsys.readouterr().out
    assert "PASS: Exact production key identity" in output
    assert "METADATA PASS ONLY" in output
    assert "No evidence uploaded" in output


def test_wrong_kms_alias_target_blocks(capsys):
    with patch.object(module, "config", return_value=_config()):
        with patch.object(module.boto3, "Session", return_value=_Session(mismatched_key=True)):
            assert module.main() == 5
    output = capsys.readouterr().out
    assert "BLOCKED: Default SSE-KMS bound to dedicated key" in output
    assert "BLOCKED: Exact production key identity" in output
    assert "METADATA PASS ONLY" not in output


def test_insecure_bucket_policy_blocks(capsys):
    with patch.object(module, "config", return_value=_config()):
        with patch.object(module.boto3, "Session", return_value=_Session(tls_deny=False)):
            assert module.main() == 5
    assert "BLOCKED: Bucket policy denies insecure transport" in capsys.readouterr().out


# ARTIFACT: tests/unit/test_hr20_candidate_evidence_preflight.py
# VERSION: v1.1.0-HR20-CANONICAL-ARN-CERT
# AUTHORITY BOUNDARY: Mocked metadata preflight, not real AWS IAM or EOS authorization.
# TENANT POSTURE: No tenant data or applicant identifiers.
# FAIL-CLOSED POSTURE: Bad account, key and TLS security cannot pass.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
