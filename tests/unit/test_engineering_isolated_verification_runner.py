"""TITLE: WILSY OS Engineering Isolated Runner Boundary Certificate.
VERSION: v1.6.0-DEPARTMENT-PROJECTION-SUITE-CONTRACT
CHANGELOG: v1.6.0-DEPARTMENT-PROJECTION-SUITE-CONTRACT requires the shared department projection validator in the exact Engineering client allowlist; preserves all isolation and production-denial assertions.
HISTORICAL CHANGELOG: v1.5.0-EXECUTION-UI-SUITE-CONTRACT pins the exact expanded execution desk suite.
HISTORICAL CHANGELOG: v1.4.0-INCIDENT-UI-SUITE-CONTRACT pins the exact expanded incident frontend suite without weakening isolation.
HISTORICAL CHANGELOG: v1.3.0-TENANT-ENGINEERING-SUITE-CONTRACT pins the expanded exact client allowlist and verifies the new catalogue source suite is registered.
HISTORICAL CHANGELOG: v1.0.2-EXACT-REPLICA-CONNECTION-CERT additionally denies Projects port 27018 and incorrect replica-set or arbitrary query options while permitting only Engineering's exact 27019 replica set.
HISTORICAL CHANGELOG: v1.0.1-ENGINEERING-RUNNER-BOUNDARY-CERT reserves dedicated Engineering loopback port 27019 to avoid conflicting with existing Projects verification on port 27018, without permitting production Mongo connections.
AUTHORITY: WILSY OS Core Governance.
EPITOME: Prove only approved synthetic suites, isolated loopback Mongo,
    explicit opt-in and source-derived test outcomes can be reported.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_engineering_isolated_verification_runner.py
COLLABORATION / OWNERSHIP: Engineering lab runner, read-only existing source suites.
CERTIFICATION / UPDATE DATE: 2026-12-14.
CHANGELOG: v1.5.0-EXECUTION-UI-SUITE-CONTRACT adds independently bounded Engineering HQ frontend regression suite to the synthetic runner allowlist.
CHANGELOG: v1.1.0-HIRING-CLIENT-ISOLATION-CERT verifies explicit frontend suite allowlist, disallows production and Mongo access, and preserves source-owned test evidence and absence of test-data creation.
CHANGELOG: v1.0.2-EXACT-REPLICA-CONNECTION-CERT covers allowlists,
    source-required opt-in, Mongo isolation, skipped failure and no production certification.
COMPLIANCE: AGENTS.md; semantic status colour mandate; POPIA section 19.
SECURITY / PRIVACY POSTURE: Mock subprocess; no subprocess execution, secrets or PII.
TENANT BOUNDARY: Synthetic fixtures; no tenant creation, membership or privileges.
AUTHORITY BOUNDARY: Verification reports do not attest real interview attendance.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from tools.eos.engineering import isolated_verification_runner as lab


def test_suite_allowlist_has_source_files_and_no_mutating_commands():
    """Every advertised suite is an existing exact test file, not a shell command."""
    assert len(lab.SUITES) >= 9
    for name, files in lab.SUITES.items():
        assert name and files
        assert all(path.startswith(("tests/unit/", "tests/integration/")) for path in files)
        assert all(path.endswith(".py") and (lab.REPO / path).is_file() for path in files)


@pytest.mark.parametrize("uri", [
    "mongodb://127.0.0.1:27017/",
    "mongodb://127.0.0.1:27018/?replicaSet=wilsyEngineeringVerificationRS&directConnection=true",
    "mongodb://127.0.0.1:27019/?replicaSet=wrongRS&directConnection=true",
    "mongodb://127.0.0.1:27019/?replicaSet=wilsyEngineeringVerificationRS&directConnection=true&authSource=admin",
    "mongodb://10.0.0.1:27019/",
    "mongodb://db.internal:27019/",
    "mongodb://user:password@127.0.0.1:27019/",
    "mongodb+srv://127.0.0.1/",
    "mongodb://127.0.0.1:27019/prod",
])
def test_nonisolated_mongo_targets_denied(uri):
    """Reject standard EOS, network, credentialed, DNS and non-test DB targets."""
    assert lab._isolated_mongo_uri(uri) is False


def test_exact_disposable_replica_connection_allowed():
    """Accept only local dedicated port; the running server is independently checked."""
    assert lab._isolated_mongo_uri(
        "mongodb://127.0.0.1:27019/?replicaSet=wilsyEngineeringVerificationRS&directConnection=true"
    ) is True


def test_missing_opt_in_and_unknown_suite_fail_without_subprocess(monkeypatch):
    """Block unrecognized execution and missing opt-in before a command is launched."""
    monkeypatch.delenv("WILSY_ENGINEERING_TEST_MODE", raising=False)
    with pytest.raises(lab.EngineeringLabDenied, match="ENGINEERING_ISOLATION_ACK_REQUIRED"):
        lab.execute("interview-access")
    with pytest.raises(lab.EngineeringLabDenied, match="ENGINEERING_UNKNOWN_SUITE"):
        lab.execute("../secrets")


def test_mongo_suite_requires_exact_isolation(monkeypatch):
    """Never silently reuse the standard application database."""
    monkeypatch.setenv("WILSY_ENGINEERING_TEST_MODE", "isolated")
    with pytest.raises(lab.EngineeringLabDenied, match="ENGINEERING_ISOLATED_MONGO_REQUIRED"):
        lab.execute("interview-mongo", mongo_uri="mongodb://127.0.0.1:27017/")
    with pytest.raises(lab.EngineeringLabDenied, match="ENGINEERING_MONGO_NOT_ALLOWED_FOR_UNIT_SUITE"):
        lab.execute("interview-access", mongo_uri="mongodb://127.0.0.1:27019/")


def test_hiring_client_suite_is_source_allowlisted_and_cannot_reach_live_mongo(monkeypatch):
    """Client tests run synthetic local fixtures with no production credentials or Mongo."""
    assert set(lab.CLIENT_SUITES) == {"hiring-client", "engineering-ui"}
    assert lab.CLIENT_SUITES["engineering-ui"] == (
        "client/src/__tests__/components/WilsyHeadquartersWorkspace.test.jsx",
        "client/src/__tests__/components/TenantEngineeringWork.test.jsx",
        "client/src/__tests__/components/EngineeringCatalogue.test.jsx",
        "client/src/__tests__/components/EngineeringIncidents.test.jsx",
        "client/src/__tests__/components/EngineeringWorkflowExecution.test.jsx",
        "client/src/__tests__/services/unifiedMyWorkProjection.test.js",
        "client/src/__tests__/components/EngineeringDepartmentSettings.test.jsx",
        "client/src/__tests__/services/unifiedMyWorkSync.test.js",
        "client/src/__tests__/components/FounderHrEngineeringTests.test.jsx",
    )
    assert "tests/unit/test_project_engineering_catalogue.py" in lab.SUITES["projects-delivery"]
    paths = lab.CLIENT_SUITES["hiring-client"]
    assert len(paths) == 3
    assert all(path.startswith("client/src/__tests__/components/") for path in paths)
    assert all((lab.REPO / path).is_file() for path in paths)
    monkeypatch.setenv("WILSY_ENGINEERING_TEST_MODE", "isolated")
    monkeypatch.setenv("ENV", "production")
    with pytest.raises(lab.EngineeringLabDenied, match="ENGINEERING_PRODUCTION_ENV_DENIED"):
        lab.execute("hiring-client")
    monkeypatch.setenv("ENV", "test")
    with pytest.raises(lab.EngineeringLabDenied, match="ENGINEERING_MONGO_NOT_ALLOWED_FOR_UNIT_SUITE"):
        lab.execute("hiring-client", mongo_uri="mongodb://127.0.0.1:27019/")


def test_hiring_client_executes_only_local_installed_vitest(monkeypatch):
    """Never download a test runner or execute app server commands."""
    monkeypatch.setenv("WILSY_ENGINEERING_TEST_MODE", "isolated")
    monkeypatch.setenv("ENV", "test")
    monkeypatch.setattr(lab.Path, "is_file", lambda path: True)
    monkeypatch.setattr(lab.Path, "resolve", lambda path: path)
    observed = {}
    def fake_run(command, **kwargs):
        observed["command"] = command
        observed["cwd"] = kwargs["cwd"]
        observed["env"] = kwargs["env"]
        return SimpleNamespace(returncode=0, stdout="Test Files  3 passed (3)\\nTests  32 passed (32)", stderr="")
    monkeypatch.setattr(lab.subprocess, "run", fake_run)
    result = lab.execute("hiring-client")
    assert result["result"] == "PASSED" and result["production_certified"] is False
    assert str(observed["command"][0]).endswith("client/node_modules/.bin/vitest")
    assert observed["command"][1] == "run"
    assert len(observed["command"]) == 7
    assert observed["command"][2:4] == ["--maxWorkers=1", "--testTimeout=15000"]
    assert observed["cwd"] == lab.REPO / "client"
    assert "MONGODB_URI" not in observed["env"]


def test_runner_reports_actual_process_failure_and_never_certifies_production(monkeypatch):
    """A failed pytest result cannot be presented as verified deployment."""
    monkeypatch.setenv("WILSY_ENGINEERING_TEST_MODE", "isolated")
    monkeypatch.setattr(lab.subprocess, "run", lambda *args, **kwargs: SimpleNamespace(
        returncode=1, stdout="1 failed", stderr=""
    ))
    report = lab.execute("interview-access")
    assert report["result"] == "FAILED"
    assert report["exit_code"] == 1
    assert report["scope"] == "LOCAL_ISOLATED_TEST_ONLY"
    assert report["production_certified"] is False
    assert isinstance(report["evidence_sha3_512"], str)
    assert len(report["evidence_sha3_512"]) == 128


def test_skipped_suite_is_not_passed(monkeypatch):
    """A configured suite that skips is inconclusive, not certified."""
    monkeypatch.setenv("WILSY_ENGINEERING_TEST_MODE", "isolated")
    monkeypatch.setattr(lab.subprocess, "run", lambda *args, **kwargs: SimpleNamespace(
        returncode=0, stdout="1 skipped in 0.1s", stderr=""
    ))
    report = lab.execute("interview-access")
    assert report["result"] == "INCONCLUSIVE_SKIP"
    assert report["production_certified"] is False


# ARTIFACT: tests/unit/test_engineering_isolated_verification_runner.py
# VERSION: v1.6.0-DEPARTMENT-PROJECTION-SUITE-CONTRACT
# AUTHORITY BOUNDARY: Synthetic mock source assertions only
# TENANT POSTURE: Never admits a real tenant or user
# FAIL-CLOSED POSTURE: Unknown, unsafe and skipped tests do not pass
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively
# END OF WILSY OS SOVEREIGN ARTIFACT
