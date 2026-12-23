"""
TITLE: WILSY OS Engineering Isolated Verification Runner
VERSION: v1.16.0-CANDIDATE-EVIDENCE-CUSTODY-SUITES
CHANGELOG: v1.16.0-CANDIDATE-EVIDENCE-CUSTODY-SUITES registers encrypted isolated candidate-evidence storage, provider reconciliation and authenticated Mongo custody as explicit allowlisted gates.
HISTORICAL CHANGELOG: v1.15.0-AUDITED-DEPARTMENT-CAPABILITY-SUITES requires designation HTTP/source tests and compact settings, sync and restored HR UI tests in existing suites.
HISTORICAL CHANGELOG: v1.14.0-DEPARTMENT-END-TO-END-SUITE includes the Projects attention, unified projection and shared client contract tests in mandatory isolated evidence.
HISTORICAL CHANGELOG: v1.13.0-WORKFLOW-EXECUTION-UI-CERT registers exact approval, durable claim and provider UI readback tests.
HISTORICAL CHANGELOG: v1.12.0-WORKFLOW-EXECUTION-CERT registers governed hosted workflow execution source tests in Projects delivery.
HISTORICAL CHANGELOG: v1.11.0-ENGINEERING-INCIDENT-UI-CERT registers the incident UI source acceptance alongside the existing Engineering tests.
HISTORICAL CHANGELOG: v1.10.0-ENGINEERING-INCIDENT-CERT registers the incident source lifecycle tests in Projects delivery.
HISTORICAL CHANGELOG: v1.9.0-GITHUB-PROVIDER-CERT registers the tenant GitHub installation boundary tests in Projects delivery.
HISTORICAL CHANGELOG: v1.8.0-ENGINEERING-CATALOGUE-CLIENT-CERT includes immutable catalogue revision UI acceptance.
HISTORICAL CHANGELOG: v1.7.0-ENGINEERING-CATALOGUE-CERT includes catalogue source tests in the Projects delivery suite.
HISTORICAL CHANGELOG: v1.6.0-TENANT-ENGINEERING-SOURCE-CERT adds tenant Engineering source acceptance to the canonical suite.
HISTORICAL CHANGELOG: v1.3.2-PROVIDER-INDEPENDENT-INTERVIEW-LIFECYCLE enforces named Engineering-only replica set and direct connection with no extra URI query switches.
CHANGELOG: v1.3.2-PROVIDER-INDEPENDENT-INTERVIEW-LIFECYCLE adds source-certified Projects, POS, Sales, Security, subscriptions and AI tool suites to the exact allowlist without production access or synthetic business commands.
CHANGELOG: v1.3.2-PROVIDER-INDEPENDENT-INTERVIEW-LIFECYCLE adds public Storefront intent persistence and rate-limit denial to the existing source-owned Legal acquisition suite, without claiming tenant signup.
CHANGELOG: v1.3.2-PROVIDER-INDEPENDENT-INTERVIEW-LIFECYCLE verifies SCHEDULED → CONFIRMED → IN_PROGRESS from canonical interview session registry, separate from calendar dispatch or candidate attendance proof; maintains strict source lifecycle, tenant and CAS gates.
HISTORICAL CHANGELOG: v1.3.1-STOREFRONT-RATE-LIMIT-AND-CUSTODY adds public intent source tests.
HISTORICAL CHANGELOG: v1.3.0-CROSS-PRODUCT-ENGINEERING-LAB added six business module suites.
HISTORICAL CHANGELOG: v1.2.2-STRICT-REPLICA-SET-URI constrained replica-set targets.
HISTORICAL CHANGELOG: v1.2.1-INTERVIEW-PROVIDER-BLOCKED-PROOF reserves dedicated Engineering loopback port 27019 to avoid conflicting with existing Projects verification on port 27018, without permitting production Mongo connections.
AUTHORITY: Wilsy OS Core Governance
EPITOME: Run explicit existing repository test suites from a constrained subprocess
         and record actual outcome evidence; never invent production certification.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/engineering/isolated_verification_runner.py
COLLABORATION / OWNERSHIP: Engineering test lab; existing HR19, Legal Storefront
                            and IAM test suites remain individually owned.
CERTIFICATION / UPDATE DATE: 2026-12-14
CHANGELOG: v1.14.0-DEPARTMENT-END-TO-END-SUITE includes the tenant Engineering source acceptance alongside Headquarters regression checks.
HISTORICAL CHANGELOG: v1.5.0-ENGINEERING-UI-COMPONENT-CERT adds Owner-only Engineering UI acceptance as an independent synthetic frontend suite; the combined manifest fails on its regressions.
CHANGELOG: v1.4.0-ISOLATED-HIRING-CLIENT-ACCEPTANCE adds fixed local Vitest source suites for candidate portal, booking and compact-copy contracts; disallows package download, production mode and live Mongo connection; records independent synthetic outcome evidence.
CHANGELOG: v1.3.2-PROVIDER-INDEPENDENT-INTERVIEW-LIFECYCLE expands the allowlist to source-owned HR lifecycle, workforce, CRM, billing and customer-success tests without any unrestricted command execution.
CHANGELOG: v1.3.2-PROVIDER-INDEPENDENT-INTERVIEW-LIFECYCLE adds isolated candidate consent, invitation failure and candidate portal authority suite without using external calendar/SES providers.
HISTORICAL CHANGELOG: v1.1.0-MULTIMODULE-ISOLATED-SUITES expanded source module scenarios.
HISTORICAL CHANGELOG: v1.0.0-ISOLATED-SUITE-EXECUTION introduces an allowlisted, report-producing
           local development runner with opt-in isolated Mongo certification.
COMPLIANCE: AGENTS.md; status-colour mandate; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Whitelisted subprocess environment, sanitized output,
                             no process secrets or applicant records in reports.
TENANT BOUNDARY: Synthetic unit fixtures only; Mongo suite requires local isolated
                 replica-set on port 27019, or the named disposable vendor
                 replica-set on port 27020 for candidate-evidence custody.
AUTHORITY BOUNDARY: Test command has no EOS production authorization and never
                    generates candidate attendance, employee IAM or valid consent.
FINANCIAL AUTHORITY BOUNDARY: No payment, invoice or settlement execution.
FAIL-CLOSED DECLARATION: Unknown suites, unsafe Mongo hosts, missing evidence
                         and missing explicit isolation approval are rejected.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from typing import Final
from urllib.parse import parse_qs, urlsplit


VERSION: Final[str] = "v1.16.0-CANDIDATE-EVIDENCE-CUSTODY-SUITES"
REPO: Final[Path] = Path(__file__).resolve().parents[3]
SUITES: Final[dict[str, tuple[str, ...]]] = {
    "interview-access": (
        "tests/unit/test_hr19_candidate_portal_access_http.py",
        "tests/unit/test_hr19_candidate_portal_access_registry.py",
    ),
    "legal-storefront-intent": (
        "tests/unit/test_legal_storefront_public_intent_http.py",
        "tests/unit/test_legal_storefront_public_intent_registry.py",
        "tests/unit/test_legal_storefront_public_intent_rate_limit.py",
    ),
    "iam-revocation": (
        "tests/unit/test_authorization_role_revocation_server_mount.py",
    ),
    "interview-workflow": (
        "tests/unit/test_hr19_interview_session_registry.py",
        "tests/unit/test_hr19_interview_http.py",
        "tests/unit/test_hr19_interview_outcome_registry.py",
        "tests/unit/test_hr19_interview_panel_authority.py",
    ),
    "interview-provider-blocked": (
        "tests/unit/test_hr19_interview_attendance_invitation.py",
        "tests/unit/test_hr19_interview_consent_worker.py",
        "tests/unit/test_hr19_candidate_consent_portal_http.py",
    ),
    "workforce-admission": (
        "tests/unit/test_employee_position_currentness_gate.py",
        "tests/unit/test_hr_workforce_directory_authority.py",
    ),
    "crm-relationships": (
        "tests/unit/test_crm_lead_domain.py",
        "tests/unit/test_crm_lead_registry.py",
    ),
    "billing-boundaries": (
        "tests/unit/test_billing_invoice_proof_tenant_boundary.py",
        "tests/unit/test_billing_qr_tenant_boundary.py",
    ),
    "customer-success": (
        "tests/unit/test_customer_success_case_domain.py",
        "tests/unit/test_customer_success_case_registry.py",
    ),
    "projects-delivery": (
        "tests/unit/test_project_task_registry.py",
        "tests/unit/test_engineering_department_designation.py",
        "tests/unit/test_projects_router_contract.py",
        "tests/unit/test_project_participant_registry.py",
        "tests/unit/test_project_attention_source.py",
        "tests/unit/test_unified_my_work_projection.py",
        "tests/unit/test_project_engineering_catalogue.py",
        "tests/unit/test_engineering_github_repository_provider.py",
        "tests/unit/test_project_engineering_incidents.py",
        "tests/unit/test_engineering_github_workflow_execution.py",
    ),
    "pos-operations": (
        "tests/unit/test_pos_workspace_service.py",
        "tests/unit/test_pos_workspace_router.py",
        "tests/unit/test_engineering_pos_workbench_contract.py",
    ),
    "sales-execution": (
        "tests/unit/test_sales_lead_follow_up_emitter.py",
        "tests/unit/test_sales_lead_follow_up_http.py",
    ),
    "security-response": (
        "tests/unit/test_system_services_security_incident_response_decision.py",
        "tests/unit/test_system_services_security_incident_response_execution.py",
    ),
    "subscription-authority": (
        "tests/unit/test_subscription_active_entitlement_composition_service.py",
        "tests/unit/test_subscription_term_policy.py",
    ),
    "ai-tool-governance": (
        "tests/unit/test_ai_tool_registry.py",
        "tests/unit/test_ai_tool_orchestration.py",
    ),
    "interview-mongo": (
        "tests/integration/test_hr19_candidate_portal_access_real_mongo.py",
    ),
    "candidate-evidence-custody": (
        "tests/unit/test_isolated_candidate_evidence_storage.py",
        "tests/unit/test_candidate_evidence_domain.py",
        "tests/unit/test_candidate_evidence_iam_policy.py",
        "tests/unit/test_candidate_evidence_s3_storage_adapter.py",
        "tests/unit/test_candidate_evidence_s3_reconciliation.py",
        "tests/unit/test_candidate_evidence_upload_attempt_registry.py",
        "tests/unit/test_candidate_evidence_upload_orchestrator.py",
        "tests/unit/test_candidate_evidence_upload_reconciliation.py",
    ),
    "candidate-evidence-mongo": (
        "tests/integration/test_candidate_evidence_registry_real_mongo.py",
        "tests/integration/test_candidate_evidence_upload_authenticated_http.py",
        "tests/integration/test_candidate_evidence_upload_reconciliation_real_mongo.py",
    ),
}
CLIENT_SUITES: Final[dict[str, tuple[str, ...]]] = {
    "hiring-client": (
        "client/src/__tests__/components/hrCandidatePortalAccessRequest.test.jsx",
        "client/src/__tests__/components/hrInterviewFrozenBooking.test.jsx",
        "client/src/__tests__/components/hrInterviewContextualCopy.test.js",
    ),
    "engineering-ui": (
        "client/src/__tests__/components/WilsyHeadquartersWorkspace.test.jsx",
        "client/src/__tests__/components/TenantEngineeringWork.test.jsx",
        "client/src/__tests__/components/EngineeringCatalogue.test.jsx",
        "client/src/__tests__/components/EngineeringIncidents.test.jsx",
        "client/src/__tests__/components/EngineeringWorkflowExecution.test.jsx",
        "client/src/__tests__/services/unifiedMyWorkProjection.test.js",
        "client/src/__tests__/components/EngineeringDepartmentSettings.test.jsx",
        "client/src/__tests__/services/unifiedMyWorkSync.test.js",
        "client/src/__tests__/components/FounderHrEngineeringTests.test.jsx",
    ),
}
ISOLATED_MONGO_PORT: Final[int] = 27019
MAX_OUTPUT: Final[int] = 12000


class EngineeringLabDenied(RuntimeError):
    """Fail-closed local validation error; no business or financial authority."""


def _isolated_mongo_uri(uri: str, *, candidate_evidence: bool = False) -> bool:
    """Admit only the dedicated loopback replica-set test Mongo endpoint.

    The test itself creates a distinct ephemeral database and removes it in
    a finally block; the runner does not share production credentials. The
    candidate-evidence suite admits only the separately named disposable
    vendor replica set on port 27020.
    """
    try:
        parsed = urlsplit(uri)
        if parsed.scheme != "mongodb" or parsed.username or parsed.password:
            return False
        if parsed.hostname not in {"127.0.0.1", "localhost"}:
            return False
        if candidate_evidence:
            if parsed.port != 27020:
                return False
            expected_replica_set = "wilsyVendorCertRS"
        else:
            if parsed.port != ISOLATED_MONGO_PORT:
                return False
            expected_replica_set = "wilsyEngineeringVerificationRS"
        if "," in parsed.netloc or "@" in parsed.netloc:
            return False
        if parsed.path not in {"", "/"} or parsed.fragment:
            return False
        options = parse_qs(parsed.query, strict_parsing=True)
        if options != {
            "replicaSet": [expected_replica_set],
            "directConnection": ["true"],
        }:
            return False
        return True
    except ValueError:
        return False


def _environment(mongo_uri: str | None) -> dict[str, str]:
    """Create the minimal non-production subprocess environment."""
    safe = {
        name: os.environ[name]
        for name in ("PATH", "HOME", "LANG", "LC_ALL", "VIRTUAL_ENV", "SYSTEMROOT", "TMPDIR")
        if os.environ.get(name)
    }
    safe.update({
        "PYTHONPATH": str(REPO),
        "PYTHONDONTWRITEBYTECODE": "1",
        "WILSY_ENGINEERING_TEST_MODE": "isolated",
        "WILSY_ENV": "test",
        "ENV": "test",
    })
    if mongo_uri:
        safe["HIRING_TEST_MONGODB_URI"] = mongo_uri
    return safe


def _sanitize(output: str, mongo_uri: str | None) -> str:
    """Bound diagnostic output and avoid leaking URLs or credential-like tokens."""
    if mongo_uri:
        output = output.replace(mongo_uri, "[ISOLATED_MONGO_URI]")
    output = re.sub(r"(?i)(authorization|api[_-]?key|password|token|secret)(\s*[:=]\s*)(\S+)",
                    r"\1\2[REDACTED]", output)
    return output[-MAX_OUTPUT:]


def execute(suite: str, *, mongo_uri: str | None = None) -> dict[str, object]:
    """Run only known test files and return actual subprocess evidence.

    This function never calls a production API or writes business records.
    Production-style browser, hosted provider and deployed runtime checks are
    deliberately outside this local, explicitly test-only harness.
    """
    if suite not in SUITES and suite not in CLIENT_SUITES:
        raise EngineeringLabDenied("ENGINEERING_UNKNOWN_SUITE")
    if os.environ.get("WILSY_ENGINEERING_TEST_MODE") != "isolated":
        raise EngineeringLabDenied("ENGINEERING_ISOLATION_ACK_REQUIRED")
    if os.environ.get("ENV", "").lower() == "production" or os.environ.get("WILSY_ENV", "").lower() == "production":
        raise EngineeringLabDenied("ENGINEERING_PRODUCTION_ENV_DENIED")
    if suite in {"interview-mongo", "candidate-evidence-mongo"}:
        if not mongo_uri or not _isolated_mongo_uri(
            mongo_uri, candidate_evidence=suite == "candidate-evidence-mongo",
        ):
            raise EngineeringLabDenied("ENGINEERING_ISOLATED_MONGO_REQUIRED")
    elif mongo_uri:
        raise EngineeringLabDenied("ENGINEERING_MONGO_NOT_ALLOWED_FOR_UNIT_SUITE")
    client_suite = suite in CLIENT_SUITES
    paths = CLIENT_SUITES[suite] if client_suite else SUITES[suite]
    if any(not (REPO / path).is_file() for path in paths):
        raise EngineeringLabDenied("ENGINEERING_SOURCE_SUITE_MISSING")
    if client_suite:
        binary = REPO / "client/node_modules/.bin/vitest"
        if not binary.is_file() or not binary.resolve().is_relative_to((REPO / "client").resolve()):
            raise EngineeringLabDenied("ENGINEERING_CLIENT_DEPENDENCIES_MISSING")
        command = [str(binary), "run", "--maxWorkers=1", "--testTimeout=15000", *[path.removeprefix("client/") for path in paths]]
    else:
        command = [sys.executable, "-m", "pytest", "-q", "-ra", *paths]
    started_at = datetime.now(timezone.utc).isoformat()
    try:
        result = subprocess.run(
            command, cwd=REPO / "client" if client_suite else REPO, env=_environment(mongo_uri),
            text=True, capture_output=True, timeout=240, check=False,
        )
        return_code = result.returncode
        output = (result.stdout or "")[-MAX_OUTPUT // 2:] + "\n" + (result.stderr or "")[-MAX_OUTPUT // 2:]
    except subprocess.TimeoutExpired:
        return_code = 124
        output = "Test suite exceeded bounded execution time."
    finished_at = datetime.now(timezone.utc).isoformat()
    # Skipped tests do not establish certification. Detect the configured
    # isolated-Mongo integration test's skip before declaring success.
    skipped = bool(re.search(r"(?im)\b\d+ skipped\b", output))
    no_tests = client_suite and bool(re.search(r"(?im)\b(?:no tests found|0 tests?)\b", output))
    passed = return_code == 0 and not skipped and not no_tests
    sanitized = _sanitize(output, mongo_uri)
    report: dict[str, object] = {
        "schema": "WILSY-ENGINEERING-ISOLATED-VERIFICATION/V1",
        "version": VERSION,
        "suite": suite,
        "tests": list(paths),
        "started_at": started_at,
        "finished_at": finished_at,
        "result": "PASSED" if passed else ("INCONCLUSIVE_SKIP" if (skipped or no_tests) and return_code == 0 else "FAILED"),
        "exit_code": return_code,
        "scope": "LOCAL_ISOLATED_TEST_ONLY",
        "production_certified": False,
        "evidence_sha3_512": hashlib.sha3_512(sanitized.encode("utf-8")).hexdigest(),
        "output_tail": sanitized,
    }
    return report


def main(argv: list[str] | None = None) -> int:
    """Offer discoverable suites or run one explicitly isolated verification."""
    parser = argparse.ArgumentParser(description="WILSY OS isolated engineering suite runner")
    parser.add_argument("--list", action="store_true", help="List source-owned test suites")
    parser.add_argument("--suite", choices=sorted(set(SUITES) | set(CLIENT_SUITES)))
    parser.add_argument("--mongo-uri", default=None, help="Loopback Mongo RS at port 27019, or disposable vendor RS at 27020 for candidate-evidence-mongo")
    args = parser.parse_args(argv)
    if args.list:
        print(json.dumps({"schema": "WILSY-ENGINEERING-SUITES/V1", "suites": {**SUITES, **CLIENT_SUITES}}, indent=2))
        return 0
    if not args.suite:
        parser.error("--suite is required unless --list is used")
    try:
        report = execute(args.suite, mongo_uri=args.mongo_uri)
    except EngineeringLabDenied as error:
        print(json.dumps({"result": "BLOCKED", "reason": str(error), "production_certified": False}))
        return 2
    directory = Path(tempfile.gettempdir()) / "wilsy-engineering-verification"
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    output = directory / (args.suite + ".json")
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    output.chmod(0o600)
    print(json.dumps({"result": report["result"], "evidence_path": str(output),
                      "evidence_sha3_512": report["evidence_sha3_512"],
                      "production_certified": False}, indent=2))
    return 0 if report["result"] == "PASSED" else 1


if __name__ == "__main__":
    raise SystemExit(main())

# ARTIFACT: tools/eos/engineering/isolated_verification_runner.py
# VERSION: v1.16.0-CANDIDATE-EVIDENCE-CUSTODY-SUITES
# AUTHORITY BOUNDARY: Local tests only; no production EOS or business grant
# TENANT POSTURE: Synthetic fixture tests; optional isolated local replica-set
# FAIL-CLOSED POSTURE: Explicit mode, named suite and safe Mongo URI required
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively
# END OF WILSY OS SOVEREIGN ARTIFACT
