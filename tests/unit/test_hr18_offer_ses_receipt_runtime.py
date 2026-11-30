"""TITLE: WILSY HR18 ECS SES receipt runtime fail-closed certification.
VERSION: v1.1.3-KERNEL-ONLY-MOCK-CERT
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Test explicit private runtime configuration, denied startup and bounded trusted wiring without external services.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr18_offer_ses_receipt_runtime.py
COLLABORATION / OWNERSHIP: offer_ses_receipt_runtime.py and exact IAM queue consumer.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.1.3-KERNEL-ONLY-MOCK-CERT removes the retired worker-local MongoClient monkeypatch; kernel-owned client and database are the only admitted test doubles.\nHISTORICAL CHANGELOG: v1.1.2-KERNEL-MONGO-SYNTAX-CERT restores executable assertion newlines in the canonical graph test.\nHISTORICAL CHANGELOG: v1.1.1-KERNEL-MONGO-NEGATIVE-ADMISSION adds refused alternate URI, offline kernel and wrong-client/database cases.\nHISTORICAL CHANGELOG: v1.1.0-KERNEL-MONGO-OWNERSHIP-CERT verifies the canonical kernel owns receipt-runtime Mongo lifecycle and exact database binding.\nHISTORICAL CHANGELOG: v1.0.0-RUNTIME-ADMISSION-CERT adds explicit missing-configuration and bounded-batch runtime tests.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic Mongo URI and AWS clients only; zero provider traffic.
TENANT BOUNDARY: Runtime test cannot replace real EOS transactional source isolation.
AUTHORITY BOUNDARY: A fake task role is not live AWS authorization.
FINANCIAL AUTHORITY BOUNDARY: None.
"""

from types import SimpleNamespace

import pytest

from tools.eos.saas.hr import offer_ses_receipt_runtime as runtime


ENV = {
    "WILSY_HR18_AWS_REGION": "af-south-1",
    "WILSY_HR18_RECEIPT_ROLE_ARN": "arn:aws:iam::123456789012:role/wilsy-hr18-receipts",
    "WILSY_HR18_RECEIPT_QUEUE_URL":
        "https://sqs.af-south-1.amazonaws.com/123456789012/wilsy-hr18-receipts",
    "MONGODB_URI": "mongodb://localhost:27017/wilsy?replicaSet=rs0",
    "WILSY_HR18_MONGODB_DATABASE": "wilsy",
    "WILSY_HR18_RECEIPT_BATCH_LIMIT": "2",
}


@pytest.mark.parametrize("missing", list(ENV))
def test_missing_required_runtime_source_fails_before_connections(missing):
    env = {key: value for key, value in ENV.items() if key != missing}
    with pytest.raises(runtime.OfferSesReceiptRuntimeError):
        runtime.run_receipts(environ=env)


@pytest.mark.parametrize("key,value", [
    ("WILSY_HR18_AWS_REGION", "not-a-region"),
    ("WILSY_HR18_MONGODB_DATABASE", "wilsy;drop"),
    ("WILSY_HR18_RECEIPT_BATCH_LIMIT", "0"),
    ("WILSY_HR18_RECEIPT_BATCH_LIMIT", "1000"),
    ("MONGODB_URI", "https://invalid"),
])
def test_invalid_runtime_source_rejected_without_network(key, value):
    env = dict(ENV)
    env[key] = value
    with pytest.raises(runtime.OfferSesReceiptRuntimeError):
        runtime.run_receipts(environ=env)


def test_exact_wiring_and_bounded_batch(monkeypatch):
    results = iter([
        {"state": "DELIVERED", "recipient_delivered": True},
        {"state": "EMPTY", "recipient_delivered": False},
    ])
    checked = {"closed": False, "pinged": False, "invocations": 0}

    class Mongo:
        pass

    client = Mongo()
    database = SimpleNamespace(name="wilsy", client=client)
    monkeypatch.setattr(runtime.kernel_db, "resolve_mongo_uri", lambda: ENV["MONGODB_URI"])
    def connect():
        checked["pinged"] = True
        return True, "Canonical kernel connected"
    monkeypatch.setattr(runtime.kernel_db, "connect_db", connect)
    monkeypatch.setattr(runtime.kernel_db, "get_client", lambda: client)
    monkeypatch.setattr(runtime.kernel_db, "get_database", lambda: database)
    monkeypatch.setattr(runtime.kernel_db, "disconnect_db", lambda: checked.__setitem__("closed", True))

    class Session:
        def __init__(self, region_name):
            assert region_name == "af-south-1"

        def client(self, service):
            assert service in {"sts", "sqs"}
            return object()

    class Consumer:
        def __init__(self, **kwargs):
            assert kwargs["mongo_client"] is client
            assert kwargs["database"] is database
            assert kwargs["expected_role_arn"] == ENV["WILSY_HR18_RECEIPT_ROLE_ARN"]
            assert kwargs["expected_region"] == "af-south-1"

        def process_one(self, **kwargs):
            checked["invocations"] += 1
            return next(results)

    monkeypatch.setattr(runtime.boto3, "Session", Session)
    monkeypatch.setattr(runtime, "OfferSesQueueConsumer", Consumer)
    assert runtime.run_receipts(environ=ENV) == {
        "receipts_processed": 1, "delivered_receipts": 1,
    }
    assert checked == {"closed": True, "pinged": True, "invocations": 2}



def test_alternate_receipt_uri_cannot_bypass_canonical_kernel(monkeypatch):
    monkeypatch.setattr(runtime.kernel_db, "resolve_mongo_uri",
                        lambda: "mongodb://127.0.0.1:27017/other")
    monkeypatch.setattr(runtime.kernel_db, "connect_db",
                        lambda: pytest.fail("mismatched URI must deny before connecting"))
    with pytest.raises(runtime.OfferSesReceiptRuntimeError) as error:
        runtime.run_receipts(environ=ENV)
    assert error.value.code == "OFFER_RECEIPT_RUNTIME_CANONICAL_URI_MISMATCH"


def test_disconnected_kernel_denies_receipt_runtime_before_aws(monkeypatch):
    monkeypatch.setattr(runtime.kernel_db, "resolve_mongo_uri", lambda: ENV["MONGODB_URI"])
    monkeypatch.setattr(runtime.kernel_db, "connect_db", lambda: (False, "offline"))
    monkeypatch.setattr(runtime.boto3, "Session",
                        lambda **_kwargs: pytest.fail("AWS must not be called"))
    with pytest.raises(runtime.OfferSesReceiptRuntimeError) as error:
        runtime.run_receipts(environ=ENV)
    assert error.value.code == "OFFER_RECEIPT_RUNTIME_CANONICAL_DATABASE_UNAVAILABLE"


@pytest.mark.parametrize("wrong_database,wrong_client", [(True, False), (False, True)])
def test_receipt_runtime_refuses_wrong_kernel_graph_and_releases_client(
    monkeypatch, wrong_database, wrong_client,
):
    client = object()
    database = SimpleNamespace(
        name="foreign" if wrong_database else "wilsy",
        client=object() if wrong_client else client,
    )
    closed = []
    monkeypatch.setattr(runtime.kernel_db, "resolve_mongo_uri", lambda: ENV["MONGODB_URI"])
    monkeypatch.setattr(runtime.kernel_db, "connect_db", lambda: (True, "connected"))
    monkeypatch.setattr(runtime.kernel_db, "get_client", lambda: client)
    monkeypatch.setattr(runtime.kernel_db, "get_database", lambda: database)
    monkeypatch.setattr(runtime.kernel_db, "disconnect_db", lambda: closed.append(True))
    monkeypatch.setattr(runtime.boto3, "Session",
                        lambda **_kwargs: pytest.fail("AWS must not be called"))
    with pytest.raises(runtime.OfferSesReceiptRuntimeError) as error:
        runtime.run_receipts(environ=ENV)
    assert error.value.code == "OFFER_RECEIPT_RUNTIME_DATABASE_OWNERSHIP_MISMATCH"
    assert closed == [True]



# ARTIFACT: tests/unit/test_hr18_offer_ses_receipt_runtime.py
# VERSION: v1.1.3-KERNEL-ONLY-MOCK-CERT
# AUTHORITY BOUNDARY: Synthetic runtime assembly does not authorize any provider call.
# TENANT POSTURE: Live exact-tenant source verifier remains mandatory.
# FAIL-CLOSED POSTURE: Configuration omission and malformed values deny execution.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
