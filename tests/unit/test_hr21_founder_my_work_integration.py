"""TITLE: WILSY Founder submitted interview plan unified My Work integration.
VERSION: v1.0.0-HR21-FOUNDER-MY-WORK-ADMISSION-CERT
AUTHORITY: WILSY OS Core Governance.
EPITOME: Verify separate EOS Founder IAM gates source read and no access
by absence of authority, or from a foreign principal.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr21_founder_my_work_integration.py
COLLABORATION / OWNERSHIP: unified My Work and Founder plan source.
CERTIFICATION / UPDATE DATE: 2026-12-02.
CHANGELOG: v1.0.0-HR21-FOUNDER-MY-WORK-ADMISSION-CERT proves denied source
omission, authorized source projection, cross-principal and source outage denial.
COMPLIANCE: AGENTS.md; POPIA section 19.
SECURITY / PRIVACY POSTURE: Synthetic transaction only.
TENANT BOUNDARY: WILSY principal and tenant matched by EOS.
AUTHORITY BOUNDARY: Never creates or delegates an Owner assignment.
FINANCIAL AUTHORITY BOUNDARY: No financial operation.
"""
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from tools.eos.api import unified_my_work_router as route
from tools.eos.workspaces.service.unified_my_work_projection import build_unified_my_work
from datetime import datetime, timezone


TENANT = "WILSYTENANT-4CD2FZ4O"
PRINCIPAL = "synthetic-owner"
PLAN = "IAP-" + "A" * 32
REQ = "REQ-" + "B" * 24


class Session:
    def __enter__(self):
        return self

    def __exit__(self, *args):
        return None

    def with_transaction(self, callback, **kwargs):
        return callback(object())


class Client:
    def start_session(self):
        return Session()


def context(tenant=TENANT, principal=PRINCIPAL):
    return SimpleNamespace(
        tenant_id=tenant,
        identity=SimpleNamespace(identity_id=principal),
    )


def kwargs(**extra):
    return {
        "tenant_id": TENANT,
        "principal_id": PRINCIPAL,
        "headcount_read": None, "headcount_submit": None,
        "headcount_decide": None, "offer_read": None, "offer_submit": None,
        "offer_decide": None, "offer_send": None,
        **extra,
    }


def test_authorized_founder_is_only_source_that_adds_submitted_plan(monkeypatch):
    monkeypatch.setattr(route, "get_client", lambda: Client())
    monkeypatch.setattr(route, "get_database", lambda: object())
    captured = []
    def source(**inputs):
        captured.append(inputs)
        return {
            "tenant_id": TENANT,
            "items": [{
                "tenant_id": TENANT,
                "work_item_id": "FOUNDER_PLAN:" + PLAN + ":" + REQ,
                "kind": "HR_FOUNDER_INTERVIEW_PLAN_DECISION",
                "title": "Founder interview standard decision",
                "status": "OPEN", "priority": "HIGH", "revision": 2,
                "owner_principal_id": PRINCIPAL,
            }],
        }
    monkeypatch.setattr(route, "project_founder_interview_plan_work", source)
    assert route._read_hr(**kwargs()) is None
    assert captured == []
    result = route._read_hr(**kwargs(founder_plan_decide=context()))
    assert len(captured) == 1
    assert captured[0]["tenant_id"] == TENANT
    assert captured[0]["principal_id"] == PRINCIPAL
    assert len(result["items"]) == 1
    projection = build_unified_my_work(
        tenant_id=TENANT, principal_id=PRINCIPAL,
        now=datetime(2026,12,2,tzinfo=timezone.utc), hr=result,
    )
    assert projection["items"][0]["kind"] == "HR_FOUNDER_INTERVIEW_PLAN_DECISION"
    assert projection["items"][0]["revision"] == 2
    assert projection["items"][0]["owner_principal_id"] == PRINCIPAL
    assert projection["authority"]["permits_approval"] is False


def test_foreign_principal_founder_context_denied_before_source_read(monkeypatch):
    monkeypatch.setattr(route, "get_client", lambda: pytest.fail("client read"))
    with pytest.raises(HTTPException) as denied:
        route._read_hr(**kwargs(founder_plan_decide=context(principal="foreign")))
    assert denied.value.status_code == 403


def test_authorized_founder_source_outage_must_not_be_verified_empty(monkeypatch):
    monkeypatch.setattr(route, "get_client", lambda: None)
    monkeypatch.setattr(route, "get_database", lambda: None)
    with pytest.raises(HTTPException) as denied:
        route._read_hr(**kwargs(founder_plan_decide=context()))
    assert denied.value.status_code == 503
    assert denied.value.detail == "MY_WORK_FOUNDER_PLAN_SOURCE_UNAVAILABLE"


# ARTIFACT: tests/unit/test_hr21_founder_my_work_integration.py
# VERSION: v1.0.0-HR21-FOUNDER-MY-WORK-ADMISSION-CERT
# AUTHORITY BOUNDARY: Pure synthetic read-only tests.
# TENANT POSTURE: Exact authenticated WILSY principal.
# FAIL-CLOSED POSTURE: Unauthorized, foreign and unavailable deny.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
