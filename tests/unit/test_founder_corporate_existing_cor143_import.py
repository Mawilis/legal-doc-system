"""Issue HR16: Exact historical CoR14.3 reuse, without manual file selection.

TITLE: WILSY Founder Existing CoR14.3 Import Certification
VERSION: v1.1.0-ENTERPRISE-ENQUIRY-INTAKE-CERT
AUTHORITY: Signed-in Founder source custody only; synthetic test HTTP context.
EPITOME: Verify pre-existing source fingerprint, no path substitution,
same protected KMS/S3 upload semantics and refusal of changed bytes.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_founder_corporate_existing_cor143_import.py
COLLABORATION / OWNERSHIP: HR16 EOS Source and Protected Evidence Security
CERTIFICATION / UPDATE DATE: 2026-11-30
CHANGELOG: v1.1.0-ENTERPRISE-ENQUIRY-INTAKE-CERT adds invalid payload, future-date and non-attestation tests.
HISTORICAL CHANGELOG: v1.0.0-EXISTING-COR143-IMPORT-CERT checks source and HTTP admission.
COMPLIANCE: POPIA section 19; GDPR article 32; ISO 27001.
SECURITY / PRIVACY POSTURE: No private document content in test logs.
TENANT BOUNDARY: Canonical Founder only, no arbitrary document path accepted.
AUTHORITY BOUNDARY: Historic registration certificate is not current CIPC proof.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from __future__ import annotations

import asyncio
from datetime import date
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from tools.eos.api import founder_corporate_evidence_router as subject


def test_existing_repository_source_matches_pinned_original() -> None:
    """CI verifies the already-known original has not been substituted."""
    path = Path(subject.__file__).resolve().parents[3] / subject._EXISTING_COR143_RELATIVE_PATH
    payload = subject._existing_cor143_bytes(path)
    assert payload.startswith(b"%PDF-")
    assert sha256(payload).hexdigest() == subject._EXISTING_COR143_SHA256
    assert subject._EXISTING_COR143_ISSUED == date(2024, 10, 2)


def test_modified_and_missing_source_fails_before_storage(tmp_path: Path) -> None:
    missing = tmp_path / "none.pdf"
    with pytest.raises(HTTPException) as err:
        subject._existing_cor143_bytes(missing)
    assert err.value.status_code == 409
    wrong = tmp_path / "source.pdf"
    wrong.write_bytes(b"%PDF-" + b"f" * 200 + b"%%EOF")
    with pytest.raises(HTTPException) as err:
        subject._existing_cor143_bytes(wrong)
    assert err.value.status_code == 409


def test_source_symlink_is_rejected(tmp_path: Path) -> None:
    source = tmp_path / "source.pdf"
    source.write_bytes(b"%PDF-" + b"x" * 120 + b"%%EOF")
    link = tmp_path / "link.pdf"
    link.symlink_to(source)
    with pytest.raises(HTTPException, match=""):
        subject._existing_cor143_bytes(link)


def test_authenticated_import_reuses_existing_protected_endpoint(monkeypatch) -> None:
    """No alternate IAM, private bucket or document persistence path created."""
    calls = []
    async def protected_registration(**kwargs):
        file = kwargs["file"]
        payload = await file.read()
        calls.append({**kwargs, "file": None, "payload_sha256": sha256(payload).hexdigest()})
        await file.close()
        return {"record": {"status": "CUSTODIED_PENDING_VERIFICATION"},
                "replayed": False}
    monkeypatch.setattr(subject, "register_corporate_evidence", protected_registration)
    owner = SimpleNamespace(identity=object(), tenant_id=subject.TENANT)
    outcome = asyncio.run(subject.import_existing_cor143(context=owner))
    assert outcome["record"]["status"] == "CUSTODIED_PENDING_VERIFICATION"
    assert len(calls) == 1
    assert calls[0]["document_kind"] == "CIPC_COR14_3"
    assert calls[0]["claimed_document_date"] == date(2024, 10, 2)
    assert calls[0]["payload_sha256"] == subject._EXISTING_COR143_SHA256
    assert calls[0]["context"] is owner
    assert calls[0]["idempotency_key"].startswith("wilsy-founder-existing-cor143-")



def test_enquiry_public_projection_does_not_attest_director() -> None:
    """A Founder-supplied screenshot never becomes independent CIPC truth."""
    result = subject._enquiry_public({
        "evidence_id": "CEN-" + "A" * 32,
        "observation_date": "2026-11-30",
        "source_evidence_id": "CEV-" + "B" * 32,
        "status": "CUSTODIED_PENDING_INDEPENDENT_VERIFICATION",
    })
    assert result["document_kind"] == "CIPC_ENTERPRISE_ENQUIRY_SCREENSHOT"
    assert result["source_assertions_independently_verified"] is False
    assert result["current_director_verified"] is False
    assert result["independent_review_recorded"] is False
    assert result["employment_admitted"] is False
    assert "observed_director_status" not in result
    assert "principal_id" not in result
    assert "object_key" not in result


def test_enquiry_rejects_invalid_payload_before_ledger_or_s3(monkeypatch) -> None:
    """Reject spoofed image bytes before any evidence-store interaction."""
    from io import BytesIO
    from starlette.datastructures import Headers
    from fastapi import UploadFile
    from fastapi import HTTPException

    def forbidden():
        raise AssertionError("storage must not be reached for invalid image")
    monkeypatch.setattr(subject, "_source", forbidden)
    upload = UploadFile(
        file=BytesIO(b"NOT-A-PNG" + b"X" * 200),
        filename="enquiry.png",
        headers=Headers({"content-type": "image/png"}),
    )
    owner = SimpleNamespace(identity=object(), tenant_id=subject.TENANT)
    with pytest.raises(HTTPException) as error:
        asyncio.run(subject.register_enterprise_enquiry_observation(
            observation_date=date(2026, 11, 30), file=upload,
            idempotency_key="enterprise-enquiry-test-20261130", context=owner,
        ))
    assert error.value.status_code == 422
    assert error.value.detail == "CIPC_ENQUIRY_IMAGE_INVALID"


def test_enquiry_rejects_future_observation_before_storage(monkeypatch) -> None:
    """Observation cannot be backfilled with a future asserted CIPC date."""
    from datetime import timedelta
    from io import BytesIO
    from starlette.datastructures import Headers
    from fastapi import UploadFile
    from fastapi import HTTPException

    def forbidden():
        raise AssertionError("storage must not be reached for future observation")
    monkeypatch.setattr(subject, "_source", forbidden)
    upload = UploadFile(
        file=BytesIO(bytes.fromhex("89504e470d0a1a0a") + b"X" * 200),
        filename="enquiry.png",
        headers=Headers({"content-type": "image/png"}),
    )
    owner = SimpleNamespace(identity=object(), tenant_id=subject.TENANT)
    with pytest.raises(HTTPException) as error:
        asyncio.run(subject.register_enterprise_enquiry_observation(
            observation_date=date.today() + timedelta(days=1),
            file=upload, idempotency_key="enterprise-enquiry-future-test",
            context=owner,
        ))
    assert error.value.status_code == 422
    assert error.value.detail == "CIPC_ENQUIRY_OBSERVATION_DATE_FUTURE"


# ARTIFACT: tests/unit/test_founder_corporate_existing_cor143_import.py
# VERSION: v1.1.0-ENTERPRISE-ENQUIRY-INTAKE-CERT
# AUTHORITY BOUNDARY: No self-certified CIPC director status or employee admission.
# TENANT POSTURE: Exact existing CoR14.3 source, no dynamic file paths.
# FAIL-CLOSED POSTURE: Source substitution and missing source deny before custody.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
