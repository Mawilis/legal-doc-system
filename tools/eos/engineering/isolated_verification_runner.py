"""
TITLE: WILSY OS Engineering Isolated Verification Runner
VERSION: v1.5.7-POS-ENGINEERING-WORKBENCH-CERT
CHANGELOG: v1.5.7-POS-ENGINEERING-WORKBENCH-CERT aligns the sovereign artifact end seal with the certified runner version; no execution or admission behavior changes.
CHANGELOG: v1.5.6-POS-ENGINEERING-WORKBENCH-CERT adds the Headquarters POS practice, operations and source-verification contract to the fixed POS allowlist.
CHANGELOG: v1.5.5-HR21-CALENDAR-SIDECAR-CERT adds a fixed calendar IAM, OAuth callback, worker STS and least-privilege client suite plus real-Mongo outbox/connection/worker evidence.
CHANGELOG: v1.5.3-CANDIDATE-IDENTITY-PROOF-CERT adds candidate enrollment issuer-signed subject/profile/principal proof verification to the isolated unit suite.
HISTORICAL CHANGELOG: v1.5.2-SES-WORKER-ADMISSION-CERT adds synthetic no-network SES worker STS role, region, verified sender and candidate portal policy checks to the provider-blocked interview suite.
HISTORICAL CHANGELOG: v1.5.1-CANDIDATE-ENROLLMENT-MONGO-CERT adds real disposable-replica-set candidate enrollment proposal, maker-checker, trusted-policy, rejection, renewal, CAS and audit certification to the isolated interview-mongo allowlist.
CHANGELOG: v1.3.2-PROVIDER-INDEPENDENT-INTERVIEW-LIFECYCLE enforces named Engineering-only replica set and direct connection with no extra URI query switches.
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
CERTIFICATION / UPDATE DATE: 2026-12-08
CHANGELOG: v1.5.1-CANDIDATE-ENROLLMENT-MONGO-CERT adds real disposable-replica-set candidate enrollment proposal, maker-checker, trusted-policy, rejection, renewal, CAS and audit certification to the isolated interview-mongo allowlist.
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
                 replica-set on port 27019 and a disposable database.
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


VERSION: Final[str] = "v1.5.5-HR21-CALENDAR-SIDECAR-CERT"
REPO: Final[Path] = Path(__file__).resolve().parents[3]
SUITES: Final[dict[str, tuple[str, ...]]] = {
    "interview-access": (
        "tests/unit/test_hr19_candidate_portal_access_http.py",
        "tests/unit/test_hr19_candidate_portal_access_registry.py",
        "tests/unit/test_candidate_enrollment_policy_registry.py",
        "tests/unit/test_candidate_enrollment_registry_lifecycle.py",
        "tests/unit/test_candidate_enrollment_identity_attestation.py",
        "tests/unit/test_candidate_enrollment_router.py",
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
        "tests/unit/test_hr19_interview_invitation_ses_worker.py",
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
        "tests/unit/test_project_participant_registry.py",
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
    "employee-admission": (
        "tests/unit/test_hr_candidate_employee_admission_boundaries.py",
        "tests/unit/test_candidate_capacity_registry.py",
        "tests/unit/test_candidate_activation_delivery_outbox.py",
        "tests/unit/test_staged_employee_identity_binding.py",
        "tests/unit/test_candidate_principal_activation.py",
    ),
    "interview-calendar": (
        "tests/unit/test_hr21_calendar_http_admission.py",
        "tests/unit/test_hr21_calendar_event_status_readback.py",
        "tests/unit/test_hr21_calendar_oauth_provider.py",
        "tests/unit/test_hr21_calendar_oauth_router.py",
        "tests/unit/test_hr21_interview_calendar_provider.py",
        "tests/unit/test_hr21_calendar_worker_runtime_iam.py",
        "tests/unit/test_tenant_authorization.py",
        "tests/unit/test_tenant_authority_policy.py",
        "tests/unit/test_permission_namespace.py",
        "tests/unit/test_roles.py",
    ),
    "interview-mongo": (
        "tests/integration/test_hr19_candidate_portal_access_real_mongo.py",
        "tests/integration/test_candidate_enrollment_registry_real_mongo.py",
        "tests/integration/test_hr21_calendar_worker_real_mongo.py",
        "tests/integration/test_hr21_calendar_event_outbox_real_mongo.py",
        "tests/integration/test_hr21_calendar_connection_real_mongo.py",
    ),
}
CLIENT_SUITES: Final[dict[str, tuple[str, ...]]] = {
    "hiring-client": (
        "client/src/__tests__/components/hrCandidatePortalAccessRequest.test.jsx",
        "client/src/__tests__/components/hrInterviewFrozenBooking.test.jsx",
        "client/src/__tests__/components/hrInterviewContextualCopy.test.js",
        "client/src/__tests__/components/hrCalendarConnectionEnrollment.test.jsx",
        "client/src/__tests__/components/hrCalendarOAuthCallback.test.js",
        "client/src/services/hrService.test.js",
    ),
    "engineering-ui": (
        "client/src/__tests__/components/WilsyHeadquartersWorkspace.test.jsx",
    ),
}
ISOLATED_MONGO_PORT: Final[int] = 27019
MAX_OUTPUT: Final[int] = 12000


class EngineeringLabDenied(RuntimeError):
    """Fail-closed local validation error; no business or financial authority."""


def _isolated_mongo_uri(uri: str) -> bool:
    """Admit only the dedicated loopback replica-set test Mongo endpoint.

    The test itself creates a distinct ephemeral database and removes it in
    a finally block; the runner does not share production credentials.
    """
    try:
        parsed = urlsplit(uri)
        if parsed.scheme != "mongodb" or parsed.username or parsed.password:
            return False
        if parsed.hostname not in {"127.0.0.1", "localhost"}:
            return False
        if parsed.port != ISOLATED_MONGO_PORT:
            return False
        if "," in parsed.netloc or "@" in parsed.netloc:
            return False
        if parsed.path not in {"", "/"} or parsed.fragment:
            return False
        options = parse_qs(parsed.query, strict_parsing=True)
        if options != {
            "replicaSet": ["wilsyEngineeringVerificationRS"],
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
    if suite == "interview-mongo":
        if not mongo_uri or not _isolated_mongo_uri(mongo_uri):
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
        command = [str(binary), "run", *[path.removeprefix("client/") for path in paths]]
    else:
        command = [sys.executable, "-m", "pytest", "-q", "-ra", *paths]
    started_at = datetime.now(timezone.utc).isoformat()
    try:
        result = subprocess.run(
            command, cwd=REPO / "client" if client_suite else REPO, env=_environment(mongo_uri),
            text=True, capture_output=True, timeout=240, check=False,
        )
        return_code = result.returncode
        output = (result.stdout or "") + "\n" + (result.stderr or "")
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
    parser.add_argument("--mongo-uri", default=None, help="Loopback Mongo RS at port 27019 only")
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
# VERSION: v1.5.7-POS-ENGINEERING-WORKBENCH-CERT
# AUTHORITY BOUNDARY: Local tests only; no production EOS or business grant
# TENANT POSTURE: Synthetic fixture tests; optional isolated local replica-set
# FAIL-CLOSED POSTURE: Explicit mode, named suite and safe Mongo URI required
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively
# END OF WILSY OS SOVEREIGN ARTIFACT
