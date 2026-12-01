"""TITLE: WILSY HR18 canonical Offers read transaction source isolation.
VERSION: v1.0.0-READ-ISOLATION-REGRESSION
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Prove legitimate read-only Offers and Candidates use the EOS snapshot without unrelated signer/candidate-evidence index writes.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr18_offer_read_transaction_isolation.py
COLLABORATION / OWNERSHIP: HiringLifecycleRegistry, tenant HTTP authorization boundary, MongoDB snapshot-read transaction; same route used for command writes.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.0.0-READ-ISOLATION-REGRESSION validates read-only source availability without index writes; command index initialization and unavailable database remain fail-closed.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic local test doubles; no candidate PII, credentials or provider data.
TENANT BOUNDARY: No HTTP IAM substitute; tests only the transaction seam following independent tenant/capacity authentication.
AUTHORITY BOUNDARY: No permission grant or proof of authenticated user workflow; EOS remains authoritative.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from __future__ import annotations

from types import SimpleNamespace
from fastapi import HTTPException
import pytest

from tools.eos.api import hiring_lifecycle_router as hiring


class _Database:
    """Minimal database exposing canonical collections, no live Mongo dependency."""

    def get_collection(self, name, **_kwargs):
        return SimpleNamespace(name=name)

    def __getitem__(self, name):
        return self.get_collection(name)


class _Session:
    def __init__(self):
        self.settings = None

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def with_transaction(self, callback, **kwargs):
        self.settings = kwargs
        return callback(self)


def _runtime(monkeypatch):
    database = _Database()
    session = _Session()
    monkeypatch.setattr(hiring, "get_database", lambda: database)
    monkeypatch.setattr(hiring, "get_client", lambda: SimpleNamespace(start_session=lambda: session))
    monkeypatch.setattr(hiring, "_registry", lambda _db: object())
    return session


def test_offer_source_read_never_prepares_signature_custody_indexes(monkeypatch):
    session = _runtime(monkeypatch)

    def forbidden(*_args, **_kwargs):
        pytest.fail("GET must not provision unrelated custody, signer or candidate indexes")

    for owner in (
        hiring.HiringLifecycleRegistry,
        hiring.CandidateEvidenceRegistry,
        hiring.InstitutionalSignatureEvidenceRegistry,
        hiring.InstitutionalSignerEnrollmentRegistry,
    ):
        monkeypatch.setattr(owner, "ensure_indexes", forbidden)
    received = hiring._transaction(lambda registry, tx: (registry, tx), read_only=True)
    assert received[1] is session
    assert session.settings["read_concern"].level == "snapshot"
    assert session.settings["write_concern"].document["w"] == "majority"


def test_commands_still_provision_all_canonical_indexes(monkeypatch):
    _runtime(monkeypatch)
    checks = []
    for name, owner in (
        ("candidate_offer", hiring.HiringLifecycleRegistry),
        ("candidate_evidence", hiring.CandidateEvidenceRegistry),
        ("signature_evidence", hiring.InstitutionalSignatureEvidenceRegistry),
        ("signer_enrollment", hiring.InstitutionalSignerEnrollmentRegistry),
    ):
        monkeypatch.setattr(
            owner, "ensure_indexes", lambda *_args, _name=name, **_kwargs: checks.append(_name)
        )
    assert hiring._transaction(lambda _registry, _session: "AUTHORIZED_COMMAND") == "AUTHORIZED_COMMAND"
    assert checks == [
        "candidate_offer", "candidate_evidence", "signature_evidence", "signer_enrollment",
    ]


def test_source_read_denies_missing_kernel_database(monkeypatch):
    monkeypatch.setattr(hiring, "get_client", lambda: None)
    monkeypatch.setattr(hiring, "get_database", lambda: None)
    with pytest.raises(HTTPException) as caught:
        hiring._transaction(lambda _registry, _session: [], read_only=True)
    assert caught.value.status_code == 503
    assert caught.value.detail == "HIRING_DATABASE_UNAVAILABLE"


def test_source_read_denies_transaction_failure_instead_of_returning_empty(monkeypatch):
    session = _runtime(monkeypatch)
    def broken(_registry, _session):
        raise RuntimeError("simulated source outage")
    with pytest.raises(HTTPException) as caught:
        hiring._transaction(broken, read_only=True)
    assert caught.value.status_code == 503
    assert caught.value.detail == "HIRING_TRANSACTION_UNAVAILABLE"
    assert session.settings["read_concern"].level == "snapshot"


# ARTIFACT: tests/unit/test_hr18_offer_read_transaction_isolation.py
# VERSION: v1.0.0-READ-ISOLATION-REGRESSION
# AUTHORITY BOUNDARY: Tests preserve original kernel Mongo and role gates; no browser/source fabrication.
# TENANT POSTURE: No tenant fallback; no data fixture simulates production success.
# FAIL-CLOSED POSTURE: Source or transaction error is never an empty offer register.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
