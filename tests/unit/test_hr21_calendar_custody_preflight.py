"""TITLE: WILSY HR21 metadata-only custody gate certification.
VERSION: v1.2.0-HR21-KMS-DENIAL-DIAGNOSTIC-CERT
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Prove absent Mongo primary, non-replica source, missing KMS customer key
and metadata-only positive readiness do not claim actual token persistence.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr21_calendar_custody_preflight.py
COLLABORATION / OWNERSHIP: interview_calendar_custody_preflight.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.2.0-HR21-KMS-DENIAL-DIAGNOSTIC-CERT verifies KMS metadata access denial is classified without echoing AWS exceptions.\nHISTORICAL CHANGELOG: v1.1.0-HR21-STANDALONE-CUSTODY-PREFLIGHT-CERT checks canonical EOS bootstrap and separate diagnostic codes.\nHISTORICAL CHANGELOG: v1.0.0-HR21-CUSTODY-PREFLIGHT-CERT tests exact fail-closed
read-only Mongo/KMS behavior with synthetic metadata.
COMPLIANCE: AGENTS.md; POPIA section 19.
SECURITY / PRIVACY POSTURE: No credentials or network.
TENANT BOUNDARY: No tenant documents accessed.
AUTHORITY BOUNDARY: Never treats metadata as actual custody or consent.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from tools.eos.saas.hr.interview_calendar_custody_preflight import inspect_custody, main


class FakeDatabase:
    def __init__(self, hello):
        self.hello = hello
        self.client = self
        self.admin = self
    def command(self, name):
        assert name == "hello"
        return self.hello


class FakeKms:
    def __init__(self, **overrides):
        self.data = {
            "KeyState": "Enabled",
            "KeyUsage": "ENCRYPT_DECRYPT",
            "KeyManager": "CUSTOMER",
            **overrides,
        }
    def describe_key(self, *, KeyId):
        assert KeyId == "alias/hr21"
        return {"KeyMetadata": self.data}


def test_matching_mongo_and_customer_key_remain_only_preflight():
    result = inspect_custody(
        database=FakeDatabase({"isWritablePrimary": True, "setName": "rs0"}),
        kms_client=FakeKms(), key_id="alias/hr21")
    assert result["status"] == "READY_FOR_AUTHORIZED_CUSTODY_TEST"
    assert result["failures"] == []
    assert result["token_write_verified"] is False
    assert result["provider_connection_verified"] is False


def test_missing_replica_set_and_key_fail_closed():
    result = inspect_custody(
        database=FakeDatabase({"isWritablePrimary": False}),
        kms_client=None, key_id="")
    assert result["status"] == "NOT_READY"
    assert "CALENDAR_MONGO_PRIMARY_UNAVAILABLE" in result["failures"]
    assert "CALENDAR_MONGO_REPLICA_SET_REQUIRED" in result["failures"]
    assert "CALENDAR_KMS_KEY_NOT_CONFIGURED" in result["failures"]


def test_provider_managed_key_is_not_accepted_as_customer_custody():
    result = inspect_custody(
        database=FakeDatabase({"isWritablePrimary": True, "setName": "rs0"}),
        kms_client=FakeKms(KeyManager="AWS"), key_id="alias/hr21")
    assert result["status"] == "NOT_READY"
    assert "CALENDAR_KMS_CUSTOMER_KEY_REQUIRED" in result["failures"]



def test_standalone_preflight_initializes_canonical_mongo_and_reports_key_missing(
    monkeypatch, capsys
):
    """The CLI must initialize EOS rather than assume API process state."""
    import sys
    from types import SimpleNamespace
    from tools.eos.kernel import db
    calls = []
    fake = FakeDatabase({"isWritablePrimary": True, "setName": "rs0"})
    monkeypatch.setattr(db, "connect_db", lambda: (calls.append("connect") or True, "OK"))
    monkeypatch.setattr(db, "get_database", lambda: fake)
    monkeypatch.setitem(sys.modules, "boto3", SimpleNamespace(
        client=lambda service, region_name: FakeKms()))
    monkeypatch.delenv("WILSY_HR21_CALENDAR_KMS_KEY_ID", raising=False)
    assert main() == 1
    assert calls == ["connect"]
    output = capsys.readouterr().out
    assert "CALENDAR_KMS_KEY_NOT_CONFIGURED" in output
    assert "SOURCE_UNAVAILABLE" not in output


def test_standalone_preflight_classifies_mongo_connect_failure(monkeypatch, capsys):
    """A failed EOS bootstrap must remain separate from KMS readiness."""
    import sys
    from types import SimpleNamespace
    from tools.eos.kernel import db
    monkeypatch.setattr(db, "connect_db", lambda: (False, "sensitive-detail"))
    monkeypatch.setitem(sys.modules, "boto3", SimpleNamespace(
        client=lambda service, region_name: FakeKms()))
    monkeypatch.setenv("WILSY_HR21_CALENDAR_KMS_KEY_ID", "alias/hr21")
    assert main() == 1
    output = capsys.readouterr().out
    assert "CALENDAR_MONGO_CONNECT_FAILED" in output
    assert "CALENDAR_MONGO_UNAVAILABLE" in output
    assert "sensitive-detail" not in output


def test_kms_access_denied_is_classified_without_aws_details():
    from botocore.exceptions import ClientError

    class Denied:
        def describe_key(self, *, KeyId):
            raise ClientError({"Error": {
                "Code": "AccessDeniedException",
                "Message": "private principal and key details",
            }}, "DescribeKey")

    result = inspect_custody(
        database=FakeDatabase({"isWritablePrimary": True, "setName": "rs0"}),
        kms_client=Denied(),
        key_id="alias/wilsy/hr21-calendar-oauth",
    )
    assert result["status"] == "NOT_READY"
    assert result["failures"] == ["CALENDAR_KMS_ACCESS_DENIED"]
    assert "private" not in str(result)



# ARTIFACT: tests/unit/test_hr21_calendar_custody_preflight.py
# VERSION: v1.2.0-HR21-KMS-DENIAL-DIAGNOSTIC-CERT
# AUTHORITY BOUNDARY: No live AWS or Mongo claims.
# TENANT POSTURE: No tenant records.
# FAIL-CLOSED POSTURE: Missing source refuses readiness.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
