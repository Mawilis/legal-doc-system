"""TITLE: WILSY OS HR23 Issuance Lease Regression
VERSION: v1.0.1-SOVEREIGN-AUDIT
AUTHORITY: Synthetic tests only; no live employment authority
EPITOME: Synthetic worker-lease claim, expiry and stale-token denial.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr23_employment_agreement_issuance_lease.py
COLLABORATION / OWNERSHIP: Internal worker lease and concurrency tests.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.0.1-SOVEREIGN-AUDIT supplies mandatory sovereign source metadata
without changing institutional execution semantics or synthetic test assertions.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No employee personal data or signed-document claim.
TENANT BOUNDARY: Exact tenant and agreement source references; no cross-tenant grants.
AUTHORITY BOUNDARY: Unsigned draft/lease evidence is not an employee signature.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from datetime import datetime, timedelta, timezone

import pytest
from tools.eos.saas.hr import employment_agreement_issuance_lease as worker

TENANT = "WILSYTENANT-TEST"
INTENT = "FAI-" + "A"*32
NOW = datetime(2026, 12, 3, 10, tzinfo=timezone.utc)


class Collection:
    def __init__(self):
        self.row = {
            "tenant_id": TENANT, "intent_id": INTENT,
            "status": worker.WAITING,
        }

    def _matches(self, row, query):
        for key, condition in query.items():
            if key == "$or":
                if not any(self._matches(row, sub) for sub in condition):
                    return False
            elif isinstance(condition, dict) and "$lte" in condition:
                if not isinstance(row.get(key), datetime) or row[key] > condition["$lte"]:
                    return False
            elif isinstance(condition, dict) and "$gt" in condition:
                if not isinstance(row.get(key), datetime) or row[key] <= condition["$gt"]:
                    return False
            elif row.get(key) != condition:
                return False
        return True

    def find_one_and_update(self, query, update, return_document=None):
        if not self._matches(self.row, query):
            return None
        self.row.update(update["$set"])
        for key, amount in update["$inc"].items():
            self.row[key] = self.row.get(key, 0) + amount
        return dict(self.row)

    def find_one(self, query):
        return dict(self.row) if self._matches(self.row, query) else None


def test_claim_fences_parallel_worker_and_expired_lease():
    collection = Collection()
    first = worker.claim_issuance(
        intents=collection, tenant_id=TENANT, intent_id=INTENT,
        worker_id="worker-one", now=NOW, lease_seconds=60,
    )
    assert first.attempt == 1
    with pytest.raises(worker.IssuanceLeaseError) as denied:
        worker.claim_issuance(
            intents=collection, tenant_id=TENANT, intent_id=INTENT,
            worker_id="worker-two", now=NOW + timedelta(seconds=2),
        )
    assert denied.value.code == "HR23_ISSUANCE_WORKER_NOT_CLAIMABLE"
    assert worker.assert_current_lease(
        intents=collection, tenant_id=TENANT, lease=first,
        now=NOW + timedelta(seconds=30),
    )["lease_owner"] == "worker-one"
    second = worker.claim_issuance(
        intents=collection, tenant_id=TENANT, intent_id=INTENT,
        worker_id="worker-two", now=NOW + timedelta(seconds=61),
    )
    assert second.attempt == 2
    assert second.token != first.token
    with pytest.raises(worker.IssuanceLeaseError) as stale:
        worker.assert_current_lease(
            intents=collection, tenant_id=TENANT, lease=first,
            now=NOW + timedelta(seconds=62),
        )
    assert stale.value.code == "HR23_ISSUANCE_WORKER_LEASE_STALE"
    with pytest.raises(worker.IssuanceLeaseError) as uncertain:
        worker.require_reconciliation_before_write(
            lease=second, recorded_attempt=2,
        )
    assert uncertain.value.code == "HR23_ISSUANCE_PROVIDER_RECONCILIATION_REQUIRED"


def test_first_attempt_and_tenant_scope():
    collection = Collection()
    first = worker.claim_issuance(
        intents=collection, tenant_id=TENANT, intent_id=INTENT,
        worker_id="worker-one", now=NOW,
    )
    assert worker.require_reconciliation_before_write(
        lease=first, recorded_attempt=1,
    )
    with pytest.raises(worker.IssuanceLeaseError):
        worker.assert_current_lease(
            intents=collection, tenant_id="FOREIGN-TENANT",
            lease=first, now=NOW,
        )
    with pytest.raises(worker.IssuanceLeaseError):
        worker.claim_issuance(
            intents=collection, tenant_id=TENANT, intent_id=INTENT,
            worker_id="worker-two", now=NOW, lease_seconds=0,
        )


def test_expired_first_lease_cannot_authorize_provider_write():
    collection = Collection()
    first = worker.claim_issuance(
        intents=collection, tenant_id=TENANT, intent_id=INTENT,
        worker_id="worker-one", now=NOW, lease_seconds=15,
    )
    with pytest.raises(worker.IssuanceLeaseError) as stale:
        worker.assert_current_lease(
            intents=collection, tenant_id=TENANT,
            lease=first, now=NOW + timedelta(seconds=15),
        )
    assert stale.value.code == "HR23_ISSUANCE_WORKER_LEASE_STALE"

# ARTIFACT: tests/unit/test_hr23_employment_agreement_issuance_lease.py
# VERSION: v1.0.1-SOVEREIGN-AUDIT
# AUTHORITY BOUNDARY: Worker/test evidence cannot sign or admit an employee.
# TENANT POSTURE: Exact authorized tenant/source only.
# FAIL-CLOSED POSTURE: Stale source, missing custody or invalid lease denied.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
