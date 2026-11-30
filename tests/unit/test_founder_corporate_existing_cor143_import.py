"""Issue HR16: Exact historical CoR14.3 reuse, without manual file selection.

TITLE: WILSY Founder Existing CoR14.3 Import Certification
VERSION: v1.0.0-EXISTING-COR143-IMPORT-CERT
AUTHORITY: Signed-in Founder source custody only; synthetic test HTTP context.
EPITOME: Verify pre-existing source fingerprint, no path substitution,
same protected KMS/S3 upload semantics and refusal of changed bytes.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_founder_corporate_existing_cor143_import.py
COLLABORATION / OWNERSHIP: HR16 EOS Source and Protected Evidence Security
CERTIFICATION / UPDATE DATE: 2026-11-30
CHANGELOG: v1.0.0-EXISTING-COR143-IMPORT-CERT checks source and HTTP admission.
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


# ARTIFACT: tests/unit/test_founder_corporate_existing_cor143_import.py
# VERSION: v1.0.0-EXISTING-COR143-IMPORT-CERT
# AUTHORITY BOUNDARY: No self-certified CIPC director status or employee admission.
# TENANT POSTURE: Exact existing CoR14.3 source, no dynamic file paths.
# FAIL-CLOSED POSTURE: Source substitution and missing source deny before custody.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
