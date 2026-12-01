"""TITLE: WILSY HR18 Finance command authenticated HTTP admission tests.
VERSION: v1.0.1-HR18-CANONICAL-IAM-EXCEPTION-HTTP
AUTHORITY: WILSY OS Core Governance.
EPITOME: Verify Finance budget, delegation, offer decision and queue routes
         reject missing EOS identity rather than admit anonymous spending work.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr18_offer_finance_authenticated_http.py
COLLABORATION / OWNERSHIP: Mounted hiring_lifecycle_router and EOS tenant IAM dependency.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.0.1-HR18-CANONICAL-IAM-EXCEPTION-HTTP installs the production EOS exception boundary before asserting 401 for missing credentials.
HISTORICAL CHANGELOG: v1.0.1-HR18-CANONICAL-HTTP-ERROR-HANDLERS uses production EOS exception mapping for anonymous-denial status without changing any identity dependency.
HISTORICAL CHANGELOG: v1.0.0-HR18-FINANCE-HTTP-DENIAL-CERT introduces command and read
           anonymous-denial checks with no fake token or principal.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No production identity, candidate or financial data.
TENANT BOUNDARY: Claimed header tenant alone cannot authorize any command.
AUTHORITY BOUNDARY: The EOS resolver, not test payload, owns principal admission.
FINANCIAL AUTHORITY BOUNDARY: No payment or payroll execution.
"""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.testclient import TestClient
from tools.eos.api.errors import register_error_handlers
import pytest

from tools.eos.api.errors import register_error_handlers
from tools.eos.api.hiring_lifecycle_router import router


@pytest.mark.parametrize("method,path,payload", [
    ("POST", "/api/hr/hiring/finance/delegations", {}),
    ("POST", "/api/hr/hiring/finance/delegations/FDEL-test/revoke", {}),
    ("POST", "/api/hr/hiring/finance/budgets", {}),
    ("POST", "/api/hr/hiring/finance/budgets/FBUD-test/decision", {}),
    ("POST", "/api/hr/hiring/finance/offers/OFFER-test/decision", {}),
    ("GET", "/api/hr/hiring/finance/queue", None),
])
def test_unauthenticated_finance_command_or_queue_rejected(method, path, payload):
    """Even a valid-looking tenant header never authorizes Finance commands."""
    app = FastAPI()
    register_error_handlers(app, debug=False)
    app.include_router(router, prefix="/api")
    with TestClient(app) as client:
        response = client.request(
            method, path, headers={"X-Tenant-ID": "synthetic-employer"},
            **({"json": payload} if payload is not None else {}),
        )
    assert response.status_code == 401


# ARTIFACT: tests/unit/test_hr18_offer_finance_authenticated_http.py
# VERSION: v1.0.1-HR18-CANONICAL-IAM-EXCEPTION-HTTP
# AUTHORITY BOUNDARY: No identity, no Finance action or queue.
# TENANT POSTURE: Header alone creates no entitlement or admission.
# FAIL-CLOSED POSTURE: All anonymous access returns EOS denial.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
