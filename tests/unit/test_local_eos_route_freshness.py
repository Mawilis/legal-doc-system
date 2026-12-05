"""TITLE: WILSY OS local Python EOS route-freshness regression.
VERSION: v1.0.1-NONRELOADING-PYTHON-RESTART-CERT
AUTHORITY: Local development startup presentation only; no IAM alteration.
EPITOME: Prevent healthy but stale Python EOS from hiding a newly mounted Founder
interview review route behind a React hot-reload interface.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_local_eos_route_freshness.py
COLLABORATION / OWNERSHIP: scripts/start-dev-stack.sh and canonical Python EOS.
CERTIFICATION / UPDATE DATE: 2026-12-05
CHANGELOG: v1.0.1-NONRELOADING-PYTHON-RESTART-CERT guards the exact same-checkout stale Python case even when old routes are healthy, and validates Bash syntax and
source contract for same-checkout Uvicorn-safe restart and mounted API check.
COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19.
SECURITY / PRIVACY POSTURE: No tokens, tenant data, credentials or HTTP execution.
TENANT BOUNDARY: Neither routing nor grants are changed by this test.
AUTHORITY BOUNDARY: Cannot approve an interview or create an IAM assignment.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "start-dev-stack.sh"


def test_launcher_shell_parses_and_verifies_current_api_route():
    result = subprocess.run(
        ["bash", "-n", str(SCRIPT)],
        capture_output=True, text=True, check=False,
    )
    assert result.returncode == 0, result.stderr
    source = SCRIPT.read_text()
    assert 'REQUIRED_EOS_ROUTE="/api/hr/hiring/founder-interview-plans/pending-decisions"' in source
    assert 'founder_route_registered()' in source
    assert "openapi.json" in source
    assert "refusing to reuse or terminate it" in source
    assert 'EOS_COMMAND' in source and '"$EOS_COMMAND" != *"uvicorn tools.eos.api.server:app"*' in source
    assert 'founder_route_registered && [[ "$EOS_COMMAND" == *"--reload"* ]]' in source
    assert 'kill -TERM "$EOS_LISTENER"' in source
    assert '--reload --reload-dir tools/eos' in source
    assert 'EOS is healthy but the Founder review endpoint is not mounted' in source


# ARTIFACT: tests/unit/test_local_eos_route_freshness.py
# VERSION: v1.0.1-NONRELOADING-PYTHON-RESTART-CERT
# AUTHORITY BOUNDARY: Static launcher certification only.
# TENANT POSTURE: No database or principal access.
# FAIL-CLOSED POSTURE: A stale or foreign Python listener is not silently reused.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
