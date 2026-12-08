"""TITLE: WILSY OS Engineering Browser Durable Scope Contract.
VERSION: v1.0.2-ENGINEERING-QUERY-PREDICATE-CERT
AUTHORITY: WILSY OS Core Governance.
EPITOME: Read-only Engineering browser may not invent Legal, workforce or
    Operations writes, while canonical source fixture and exact tenant survive.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_engineering_browser_scope_contract.py
COLLABORATION / OWNERSHIP: browser_cert_scope_verify.py and run-browser-cert.mjs.
CERTIFICATION / UPDATE DATE: 2026-12-08.
CHANGELOG: v1.0.2-ENGINEERING-QUERY-PREDICATE-CERT models canonical employee tenant_id/tenantId $or query, so the negative employee mutation test actually detects a forbidden write.
CHANGELOG: v1.0.2-ENGINEERING-QUERY-PREDICATE-CERT evaluates nested OR scopes using the actual query predicate and does not silently ignore forbidden employee records.
HISTORICAL CHANGELOG: v1.0.1-ENGINEERING-EMPLOYEE-TENANT-OR-CERT adds mixed-form tenant employee source assertions.
HISTORICAL CHANGELOG: v1.0.0-ENGINEERING-READ-ONLY-NEGATIVE-CERT checks legitimate
    read-only fixture, no-source, illicit Legal review, work write and employee.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
SECURITY / PRIVACY POSTURE: Synthetic identifiers and mocked read-only collections.
TENANT BOUNDARY: Only matching synthetic tenant can satisfy scope.
AUTHORITY BOUNDARY: No test issues a business command or invents evidence.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path
import sys

import pytest

E2E = Path(__file__).resolve().parents[1] / "e2e"
if str(E2E) not in sys.path:
    sys.path.insert(0, str(E2E))
spec = importlib.util.spec_from_file_location(
    "wilsy_engineering_browser_scope_verifier",
    E2E / "browser_cert_scope_verify.py",
)
assert spec is not None and spec.loader is not None
verifier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(verifier)


class ReadCollection:
    """Fake source counts by canonical collection with real tenant matching."""

    def __init__(self, *, tenant, records):
        self.tenant = tenant
        self.records = records

    def count_documents(self, query):
        assert query.get("tenant_id", self.tenant) == self.tenant
        result = 0
        def matches(item, predicate):
            for key, value in predicate.items():
                if key == "$or":
                    if not any(matches(item, option) for option in value):
                        return False
                elif isinstance(value, dict) and "$regex" in value:
                    candidate = item.get(key)
                    if not isinstance(candidate, str) or not candidate.startswith(
                        value["$regex"].removeprefix("^")
                    ):
                        return False
                elif item.get(key) != value:
                    return False
            return True

        for row in self.records:
            if matches(row, query):
                result += 1
        return result


def database(*, missing_screening=False, review=False, work=False, employee=False):
    """Return minimal scoped registry doubles, never external Mongo data."""
    tenant = "browser-tenant-test"
    return {
        "legal_conflict_screenings": ReadCollection(
            tenant=tenant, records=[] if missing_screening else [
                {"tenant_id": tenant, "screening_id": "browser-screening-test"}
            ],
        ),
        "legal_conflict_reviews": ReadCollection(
            tenant=tenant, records=[{
                "tenant_id": tenant, "screening_id": "browser-screening-test",
            }] if review else [],
        ),
        "tenant_operations_work_items": ReadCollection(
            tenant=tenant, records=[{
                "tenant_id": tenant, "title": "Headquarters source work hq-browser-test",
            }] if work else [],
        ),
        "tenant_module_work_items": ReadCollection(tenant=tenant, records=[]),
        "employees": ReadCollection(
            tenant=tenant, records=[{"tenant_id": tenant}] if employee else [],
        ),
    }


STATE = {
    "tenant_id": "browser-tenant-test",
    "screening_id": "browser-screening-test",
}


def test_read_only_engineering_fixture_can_be_verified_without_fabricated_review():
    verifier.verify_engineering_read_only(database(), STATE)


@pytest.mark.parametrize("flag,code", [
    ("missing_screening", "BROWSER_CERT_ENGINEERING_SOURCE_SCREENING_MISSING"),
    ("review", "BROWSER_CERT_ENGINEERING_UNEXPECTED_LEGAL_REVIEW"),
    ("work", "BROWSER_CERT_ENGINEERING_UNEXPECTED_WORK_COMMAND"),
    ("employee", "BROWSER_CERT_HR_DENIAL_CREATED_EMPLOYEE"),
])
def test_engineering_scope_blocks_missing_source_and_all_forbidden_mutations(flag, code):
    with pytest.raises(RuntimeError, match=code):
        verifier.verify_engineering_read_only(database(**{flag: True}), STATE)


def test_engineering_scope_denies_invalid_synthetic_identity():
    with pytest.raises(RuntimeError, match="BROWSER_CERT_ENGINEERING_SYNTHETIC_SOURCE_INVALID"):
        verifier.verify_engineering_read_only(database(), {
            "tenant_id": "WILSYTENANT-4CD2FZ4O",
            "screening_id": STATE["screening_id"],
        })


# ARTIFACT: tests/unit/test_engineering_browser_scope_contract.py
# VERSION: v1.0.2-ENGINEERING-QUERY-PREDICATE-CERT
# AUTHORITY BOUNDARY: Read-only synthetic fixtures; no business mutation
# TENANT POSTURE: Exact disposable test tenant
# FAIL-CLOSED POSTURE: Missing source or any forbidden source write fails
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively
# END OF WILSY OS SOVEREIGN ARTIFACT
