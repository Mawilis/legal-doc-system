"""WILSY HR screening identity route: exact tenant and protected name contract.

TITLE: WILSY HR Screening Identity Source Tests
VERSION: v1.2.0-DURABLE-PRINCIPAL-REVIEWER-READBACK
AUTHORITY: EOS authenticated screening identity contract
EPITOME: Prove the new endpoint only projects two protected name fields and
         source-owned principal capacity, denying absent identity rather than
         inventing or accepting a caller-supplied name.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr_screening_identity_source.py
COLLABORATION / OWNERSHIP: hiring_lifecycle_router, profile registry and tenant IAM.
CERTIFICATION / UPDATE DATE: 2026-12-09
CHANGELOG: v1.2.0-DURABLE-PRINCIPAL-REVIEWER-READBACK verifies exact tenant/principal display-name resolution, denies absent durable names independently of JWT claims, preserves actual encrypted applicant key continuity.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic only; no real applicant data.
TENANT BOUNDARY: Exact session tenant controls candidate and encrypted profile lookups.
AUTHORITY BOUNDARY: Tests do not grant IAM or mutate business records.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from __future__ import annotations
from dataclasses import dataclass
from types import SimpleNamespace
import asyncio

import pytest
from fastapi import HTTPException, Response

from tools.eos.api import hiring_lifecycle_router as module
from tools.eos.saas.auth.auth_registry import AuthRegistry, AuthRegistryTenantError


@dataclass
class Candidate:
    candidate_id: str = "CND-TEST"
    requisition_id: str = "REQ-APPROVED"
    candidate_profile_reference: str = "applicant-profile://TEST"
    stage: object = module.CandidateStage.SCREENING


class FakeRegistry:
    def get_candidate(self, *, tenant_id, candidate_id, session):
        assert tenant_id == "browser-tenant-test"
        assert candidate_id == "CND-TEST"
        assert session is not None
        return Candidate()


class FakeProfile:
    def read_profile(self, *, tenant_id, profile_reference, session, expected_requisition_id):
        assert expected_requisition_id == "REQ-APPROVED"
        assert tenant_id == "browser-tenant-test"
        assert profile_reference == Candidate.candidate_profile_reference
        assert session is not None
        return {
            "legal_given_name": "Sample",
            "legal_family_name": "Applicant",
            "contact_email": "never.return@example.invalid",
            "contact_phone": "+27000000000",
        }


def _context(username=None):
    return SimpleNamespace(
        tenant_id="browser-tenant-test",
        identity=SimpleNamespace(identity_id="EOS-PRINCIPAL", username=username),
        decision=SimpleNamespace(business_role="HR_MANAGER"),
    )


@pytest.fixture(autouse=True)
def durable_reviewer_name(monkeypatch):
    def exact_name(self, tenant_id, user_id, *, session):
        assert tenant_id == "browser-tenant-test"
        assert user_id == "EOS-PRINCIPAL"
        assert session is not None
        return "Reviewed Operator"
    monkeypatch.setattr(AuthRegistry, "read_tenant_principal_display_name", exact_name)


def test_screening_identity_returns_only_bounded_profile_names(monkeypatch):
    monkeypatch.setattr(module, "get_database", lambda: object())
    monkeypatch.setattr(module, "_profile_registry", lambda db, *, initialize_indexes: FakeProfile() if initialize_indexes is False else None)
    monkeypatch.setattr(
        module, "_transaction",
        lambda callback, **kwargs: callback(FakeRegistry(), object()),
    )
    response = Response()
    result = asyncio.run(module.read_screening_identity(
        "CND-TEST", response=response, context=_context(),
    ))
    assert response.headers["cache-control"] == "no-store, private"
    assert response.headers["pragma"] == "no-cache"
    assert result["candidate_given_name"] == "Sample"
    assert result["candidate_family_name"] == "Applicant"
    assert result["candidate_name_source"] == "EOS_PROTECTED_APPLICANT_PROFILE"
    assert result["reviewer_display_name"] == "Reviewed Operator"
    assert result["reviewer_name_source"] == "EOS_DURABLE_PRINCIPAL_PROFILE"
    assert result["reviewer_capacity"] == "HR_MANAGER"
    assert result["tenant_id"] == "browser-tenant-test"
    assert set(result).isdisjoint({"contact_email", "contact_phone", "identity_document"})


def test_screening_identity_rejects_non_screening_stage_without_decrypt(monkeypatch):
    class NonScreeningRegistry(FakeRegistry):
        def get_candidate(self, *, tenant_id, candidate_id, session):
            candidate = super().get_candidate(
                tenant_id=tenant_id, candidate_id=candidate_id, session=session,
            )
            candidate.stage = module.CandidateStage.APPLIED
            return candidate

    class NeverDecrypt(FakeProfile):
        def read_profile(self, **kwargs):
            raise AssertionError("profile must not decrypt for non-screening stage")

    monkeypatch.setattr(module, "get_database", lambda: object())
    monkeypatch.setattr(module, "_profile_registry",
                        lambda db, *, initialize_indexes: NeverDecrypt())
    monkeypatch.setattr(module, "_transaction",
                        lambda callback, **kwargs: callback(NonScreeningRegistry(), object()))
    with pytest.raises(HTTPException) as exc:
        asyncio.run(module.read_screening_identity("CND-TEST", response=Response(), context=_context()))
    assert exc.value.status_code == 409
    assert exc.value.detail == "HR_SCREENING_STAGE_REQUIRED"


def test_screening_identity_denies_absent_reviewer_name(monkeypatch):
    def missing(self, tenant_id, user_id, *, session):
        raise AuthRegistryTenantError("AUTH_PRINCIPAL_NAME_UNAVAILABLE")
    monkeypatch.setattr(AuthRegistry, "read_tenant_principal_display_name", missing)
    monkeypatch.setattr(module, "get_database", lambda: object())
    monkeypatch.setattr(module, "_profile_registry", lambda db, *, initialize_indexes: FakeProfile() if initialize_indexes is False else None)
    monkeypatch.setattr(
        module, "_transaction",
        lambda callback, **kwargs: callback(FakeRegistry(), object()),
    )
    with pytest.raises(HTTPException) as exc:
        asyncio.run(module.read_screening_identity(
            "CND-TEST", response=Response(), context=_context(username="Untrusted Token Display Name"),
        ))
    assert exc.value.status_code == 503
    assert exc.value.detail == "REVIEWER_NAMED_IDENTITY_UNAVAILABLE"



def test_screening_router_reads_same_encrypted_profile_with_durable_key(monkeypatch, tmp_path):
    """Compose the real registry twice; verify exact scoped readback and denial."""
    import os
    from tools.eos.engineering.isolated_applicant_kms import IsolatedApplicantKms
    from tools.eos.saas.hr.protected_applicant_profile_registry import (
        SCHEMA, _context as profile_context, _profile_bytes,
    )

    database_name = "wilsy_l8_8m_r3_engineering_" + "b" * 20
    directory = tmp_path.resolve() / "private"
    directory.mkdir(mode=0o700)
    key_path = directory / (database_name + ".key")
    key_path.write_bytes(os.urandom(32))
    key_path.chmod(0o600)
    environment = {
        "WILSY_HR_APPLICANT_KMS_PROVIDER": "ISOLATED_AESGCM",
        "WILSY_HR_APPLICANT_KEY_FILE": str(key_path),
        "WILSY_ENGINEERING_MANAGED_HR": "1",
        "WILSY_ENGINEERING_TEST_MODE": "isolated",
        "ENV": "development", "WILSY_ENV": "test",
        "MONGODB_URI": "mongodb://127.0.0.1:27020/" + database_name
            + "?replicaSet=wilsyVendorCertRS&directConnection=true",
        "AWS_EC2_METADATA_DISABLED": "true",
        "AWS_SHARED_CREDENTIALS_FILE": os.devnull,
        "AWS_CONFIG_FILE": os.devnull,
    }
    for name, value in environment.items():
        monkeypatch.setenv(name, value)
    reference = "applicant-profile://" + "c" * 32
    tenant = "browser-tenant-test"
    requisition = "REQ-APPROVED"
    fields = {"legal_given_name": "Sample", "legal_family_name": "Applicant",
              "contact_email": "never.return@example.invalid"}
    aad = profile_context(tenant, reference, requisition)
    payload = _profile_bytes(fields)
    cipher = IsolatedApplicantKms.from_environment().encrypt(
        KeyId="WILSY-ISOLATED-HR-APPLICANT", Plaintext=payload,
        EncryptionContext=aad,
    )["CiphertextBlob"]
    row = {"tenant_id": tenant, "profile_reference": reference,
           "requisition_id": requisition, "schema": SCHEMA,
           "ciphertext": cipher, "kms_key_id": "WILSY-ISOLATED-HR-APPLICANT"}

    class Profiles:
        def find_one(self, query, *, session):
            assert session is not None
            assert query == {"tenant_id": tenant, "profile_reference": reference}
            return row

    class Database:
        def get_collection(self, name, **kwargs):
            assert name in (module.PROFILE_COLLECTION, module.PROFILE_EVENT_COLLECTION)
            return Profiles()

    class Registry(FakeRegistry):
        def get_candidate(self, **kwargs):
            candidate = super().get_candidate(**kwargs)
            candidate.candidate_profile_reference = reference
            return candidate

    monkeypatch.setattr(module, "get_database", Database)
    monkeypatch.setattr(module, "_transaction",
                        lambda callback, **kwargs: callback(Registry(), object()))
    def read():
        response = Response()
        result = asyncio.run(module.read_screening_identity(
            "CND-TEST", response=response, context=_context(),
        ))
        assert response.headers["cache-control"] == "no-store, private"
        assert set(result).isdisjoint({"contact_email", "contact_phone"})
        return result

    assert read()["candidate_given_name"] == "Sample"
    assert read()["candidate_family_name"] == "Applicant"
    assert row["ciphertext"] == cipher
    # A new durable key cannot retroactively decrypt a legacy in-memory key.
    row["ciphertext"] = IsolatedApplicantKms().encrypt(
        KeyId="WILSY-ISOLATED-HR-APPLICANT", Plaintext=payload,
        EncryptionContext=aad,
    )["CiphertextBlob"]
    with pytest.raises(HTTPException) as exc:
        read()
    assert exc.value.status_code == 503
    assert exc.value.detail == "APPLICANT_PROFILE_DECRYPTION_UNAVAILABLE"
    row["ciphertext"] = cipher
    key_path.unlink()
    readiness = asyncio.run(module.applicant_profile_readiness(context=_context()))
    assert readiness["state"] == "BLOCKED"
    assert readiness["reason"] == "APPLICANT_ISOLATED_KEY_UNAVAILABLE"
    with pytest.raises(HTTPException) as exc:
        read()
    assert exc.value.status_code == 503
    assert exc.value.detail == "APPLICANT_ISOLATED_KEY_UNAVAILABLE"
    assert not key_path.exists()
    assert row["ciphertext"] == cipher


# ARTIFACT: tests/unit/test_hr_screening_identity_source.py
# VERSION: v1.2.0-DURABLE-PRINCIPAL-REVIEWER-READBACK
# AUTHORITY BOUNDARY: Tests only; no IAM mutation.
# TENANT POSTURE: Synthetic exact-scope contract.
# FAIL-CLOSED POSTURE: Missing names do not become printable identities.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
