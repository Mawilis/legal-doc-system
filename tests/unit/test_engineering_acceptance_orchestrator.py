"""TITLE: WILSY OS Engineering One-Command Acceptance Contract.
VERSION: v1.3.0-IMMUTABLE-SOURCE-ACCEPTANCE-TEST
AUTHORITY: WILSY OS Core Governance.
EPITOME: Certify source-owned, bounded suite orchestration, manifest truth,
    stale-evidence denial, failed-test blocking, and explicit isolation.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_engineering_acceptance_orchestrator.py
COLLABORATION / OWNERSHIP: Isolated lab orchestration, no EOS business commands.
CERTIFICATION / UPDATE DATE: 2026-12-08.
CHANGELOG: v1.3.0-IMMUTABLE-SOURCE-ACCEPTANCE-TEST preserves deterministic unit-test source identity while asserting changed/dirty Git trees fail acceptance and surface source-revision in failed_suites.
CHANGELOG: v1.2.1-GIT-MOCK-NEWLINE-CORRECTION uses genuine line-terminated mock Git output in revision-readback tests.
CHANGELOG: v1.2.1-GIT-MOCK-NEWLINE-CORRECTION checks Git HEAD and clean-source scope in generated manifests while preserving fail-closed missing evidence and no production certification.
CHANGELOG: v1.1.0-FRONTEND-MODULE-ACCEPTANCE-CERT includes Hiring client as an independently evidenced nonproduction suite in the complete module manifest and preserves failed or skipped certification gating.
CHANGELOG: v1.0.0-ENGINEERING-ACCEPTANCE-TRUTH-CERT validates one-command
    simulated suite outcomes and source-evidence freshness without Docker access.
COMPLIANCE: AGENTS.md; POPIA section 19.
SECURITY / PRIVACY POSTURE: Uses only mock subprocesses and synthetic paths.
TENANT BOUNDARY: No tenant, candidate, or principal records are created.
AUTHORITY BOUNDARY: No deployment, employment, signup or financial grant.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from tools.eos.engineering import engineering_acceptance as acceptance


def _passed(suite: str) -> dict:
    return {
        "suite": suite, "result": "PASSED",
        "evidence_sha3_512": "a" * 128,
        "production_certified": False,
    }


def test_source_revision_is_exact_and_dirty_or_unavailable_stays_unverified(monkeypatch):
    sha = "c" * 40
    def clean_git(command, **kwargs):
        return SimpleNamespace(returncode=0, stdout=sha + "\n"
                               if "rev-parse" in command else "")
    monkeypatch.setattr(acceptance.subprocess, "run", clean_git)
    assert acceptance._source_revision() == (sha, True)

    def dirty_git(command, **kwargs):
        return SimpleNamespace(returncode=0, stdout=sha + "\n"
                               if "rev-parse" in command else " M tools/example.py\n")
    monkeypatch.setattr(acceptance.subprocess, "run", dirty_git)
    assert acceptance._source_revision() == (sha, False)

    def invalid_git(command, **kwargs):
        return SimpleNamespace(returncode=1, stdout="")
    monkeypatch.setattr(acceptance.subprocess, "run", invalid_git)
    assert acceptance._source_revision() == ("UNVERIFIED", False)


def test_requires_explicit_isolation_and_rejects_production(monkeypatch, tmp_path):
    monkeypatch.setattr(acceptance, "OUTPUT_ROOT", tmp_path)
    monkeypatch.delenv("WILSY_ENGINEERING_TEST_MODE", raising=False)
    with pytest.raises(acceptance.lab.EngineeringLabDenied, match="ENGINEERING_ISOLATION_ACK_REQUIRED"):
        acceptance.execute()
    monkeypatch.setenv("WILSY_ENGINEERING_TEST_MODE", "isolated")
    monkeypatch.setenv("ENV", "production")
    with pytest.raises(acceptance.lab.EngineeringLabDenied, match="ENGINEERING_PRODUCTION_ENV_DENIED"):
        acceptance.execute()


def test_all_unit_suites_produce_complete_nonproduction_manifest(monkeypatch, tmp_path):
    monkeypatch.setenv("WILSY_ENGINEERING_TEST_MODE", "isolated")
    monkeypatch.setenv("ENV", "test")
    monkeypatch.delenv("WILSY_ENV", raising=False)
    monkeypatch.setattr(acceptance, "OUTPUT_ROOT", tmp_path)
    visited = []
    def run(suite):
        visited.append(suite)
        return _passed(suite)
    monkeypatch.setattr(acceptance.lab, "execute", run)
    monkeypatch.setattr(acceptance, "_source_revision", lambda: ("a" * 40, True))
    manifest, directory = acceptance.execute()
    assert manifest["source_revision"] == "a" * 40
    assert manifest["tracked_tree_clean"] is True
    assert manifest["result"] == "PASSED"
    assert len(visited) == len(acceptance.lab.SUITES) + len(acceptance.lab.CLIENT_SUITES) - 1
    assert "hiring-client" in visited and "hiring-client" in manifest["required_suites"]
    assert "interview-mongo" not in visited
    assert manifest["mongo_included"] is False
    assert manifest["browser_certified"] is False
    assert manifest["production_certified"] is False
    assert len(manifest["evidence_sha3_512"]) == 128
    assert json.loads((directory / "manifest.json").read_text()) == manifest


def test_client_regression_failure_blocks_complete_acceptance(monkeypatch, tmp_path):
    """A client UX failure is a real Engineering certification failure."""
    monkeypatch.setenv("WILSY_ENGINEERING_TEST_MODE", "isolated")
    monkeypatch.setenv("ENV", "test")
    monkeypatch.delenv("WILSY_ENV", raising=False)
    monkeypatch.setattr(acceptance, "OUTPUT_ROOT", tmp_path)
    def run(suite):
        report = _passed(suite)
        if suite == "hiring-client":
            report["result"] = "FAILED"
        return report
    monkeypatch.setattr(acceptance.lab, "execute", run)
    monkeypatch.setattr(acceptance, "_source_revision", lambda: ("a" * 40, True))
    manifest, directory = acceptance.execute()
    assert manifest["result"] == "FAILED"
    assert manifest["failed_suites"] == ["hiring-client"]
    assert manifest["production_certified"] is False
    assert (directory / "hiring-client.json").is_file()


def test_skipped_or_unverified_suite_fails_combined_certification(monkeypatch, tmp_path):
    monkeypatch.setenv("WILSY_ENGINEERING_TEST_MODE", "isolated")
    monkeypatch.setenv("ENV", "test")
    monkeypatch.delenv("WILSY_ENV", raising=False)
    monkeypatch.setattr(acceptance, "OUTPUT_ROOT", tmp_path)
    def run(suite):
        result = _passed(suite)
        if suite == "interview-provider-blocked":
            result["result"] = "INCONCLUSIVE_SKIP"
        return result
    monkeypatch.setattr(acceptance.lab, "execute", run)
    monkeypatch.setattr(acceptance, "_source_revision", lambda: ("a" * 40, True))
    manifest, _ = acceptance.execute()
    assert manifest["result"] == "FAILED"
    assert manifest["failed_suites"] == ["interview-provider-blocked"]


def test_midrun_revision_change_invalidates_all_local_source_certification(monkeypatch, tmp_path):
    monkeypatch.setenv("WILSY_ENGINEERING_TEST_MODE", "isolated")
    monkeypatch.setenv("ENV", "test")
    monkeypatch.delenv("WILSY_ENV", raising=False)
    monkeypatch.setattr(acceptance, "OUTPUT_ROOT", tmp_path)
    monkeypatch.setattr(acceptance.lab, "execute", lambda suite: _passed(suite))
    observed = iter([("a" * 40, True), ("b" * 40, True)])
    monkeypatch.setattr(acceptance, "_source_revision", lambda: next(observed))
    manifest, _ = acceptance.execute()
    assert manifest["result"] == "FAILED"
    assert manifest["source_revision"] == "UNVERIFIED"
    assert manifest["tracked_tree_clean"] is False
    assert manifest["failed_suites"] == ["source-revision"]
    assert manifest["production_certified"] is False


def test_mongo_requires_fresh_exact_source_evidence(monkeypatch, tmp_path):
    monkeypatch.setenv("WILSY_ENGINEERING_TEST_MODE", "isolated")
    monkeypatch.setenv("ENV", "test")
    monkeypatch.delenv("WILSY_ENV", raising=False)
    monkeypatch.setattr(acceptance, "OUTPUT_ROOT", tmp_path)
    monkeypatch.setattr(acceptance.lab, "execute", lambda suite: _passed(suite))
    launcher = tmp_path / "safe-launcher.sh"
    launcher.write_text("#!/bin/sh\nexit 0\n")
    monkeypatch.setattr(acceptance, "MONGO_SCRIPT", launcher)
    monkeypatch.setattr(acceptance.subprocess, "run", lambda *args, **kwargs: SimpleNamespace(returncode=0))
    monkeypatch.setattr(acceptance, "_source_revision", lambda: ("a" * 40, True))
    monkeypatch.setattr(acceptance, "_read_mongo_report", lambda since: _passed("interview-mongo"))
    passed, directory = acceptance.execute(include_mongo=True)
    assert passed["result"] == "PASSED"
    assert "interview-mongo" in passed["required_suites"]
    assert (directory / "interview-mongo.json").is_file()
    monkeypatch.setattr(acceptance, "_read_mongo_report", lambda since: (_ for _ in ()).throw(ValueError("STALE")))
    failed, _ = acceptance.execute(include_mongo=True)
    assert failed["result"] == "FAILED"
    assert failed["failed_suites"] == ["interview-mongo"]


# ARTIFACT: tests/unit/test_engineering_acceptance_orchestrator.py
# VERSION: v1.3.0-IMMUTABLE-SOURCE-ACCEPTANCE-TEST
# AUTHORITY BOUNDARY: Synthetic mock contract tests only
# TENANT POSTURE: No real or fake tenant is admitted
# FAIL-CLOSED POSTURE: Missing, stale, skipped and failed test reports reject acceptance
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively
# END OF WILSY OS SOVEREIGN ARTIFACT
