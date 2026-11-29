"""TITLE: WILSY OS transactional headcount requisition registry.
VERSION: v1.2.1-EXACT-TENANT-STATUS-SUMMARY
AUTHORITY: WILSY OS Core Governance; Python Kennel EOS.
EPITOME: Persists source-owned headcount requisitions and immutable lifecycle
         events with caller-owned transactions and exact-tenant paged views.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/headcount_requisition_registry.py
COLLABORATION / OWNERSHIP: Canonical HR headcount router and its domain state machine.
CERTIFICATION / UPDATE DATE: 2026-11-27.
CHANGELOG: v1.2.1-EXACT-TENANT-STATUS-SUMMARY counts all source-owned statuses in the caller transaction, avoiding paginated false zeroes.
CHANGELOG: v1.2.0-FOUNDER-DECISION-EVENT-BASIS records the exact authorized Founder compensating basis on the immutable transactional decision event while preserving ordinary event schemas and snapshot fingerprints.
CHANGELOG: v1.1.0-M03-BOUNDED-HEADCOUNT-PAGINATION adds bounded source-owned Overview list and
           snapshot-consistent total with precise tenant and session scope.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: No broader employee PII or payroll data projected.
TENANT BOUNDARY: All registry queries constrain exact caller-authorized tenant.
AUTHORITY BOUNDARY: No registry operation creates HR access; HTTP gate remains
                    RequireTenantAuthorization and caller owns transaction.
FINANCIAL AUTHORITY BOUNDARY: No payment or payroll execution; Kennel EOS exclusively.
"""

from __future__ import annotations

from collections.abc import Mapping
import hashlib
import json
from typing import Any

from pymongo import ASCENDING
from pymongo.errors import DuplicateKeyError, PyMongoError

from tools.eos.saas.domain.headcount_requisition import (
    HeadcountRequisition, RequisitionError, RequisitionStatus,
)

COLLECTION = "wilsy_headcount_requisitions"
EVENT_COLLECTION = "wilsy_headcount_requisition_events"
IDENTITY_INDEX = "wilsy_headcount_requisition_tenant_identity_unique"
IDEMPOTENCY_INDEX = "wilsy_headcount_requisition_tenant_idempotency_unique"
EVENT_IDENTITY_INDEX = "wilsy_headcount_requisition_event_identity_unique"
EVENT_REVISION_INDEX = "wilsy_headcount_requisition_event_revision_unique"


class HeadcountRequisitionRegistryError(RuntimeError):
    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


class HeadcountRequisitionRegistryConflict(HeadcountRequisitionRegistryError):
    pass


class HeadcountRequisitionNotFound(HeadcountRequisitionRegistryError):
    pass


def _exact(value: object, code: str) -> str:
    if not isinstance(value, str) or not value or value != value.strip():
        raise HeadcountRequisitionRegistryError(code)
    return value


def _session(value: object) -> object:
    if value is None:
        raise HeadcountRequisitionRegistryError("HEADCOUNT_TRANSACTION_SESSION_REQUIRED")
    return value


def _command_fingerprint(requisition: HeadcountRequisition, key: str, action: str) -> str:
    payload = {
        "tenant_id": requisition.tenant_id,
        "requisition_id": requisition.requisition_id,
        "idempotency_key": key,
        "action": action,
        "requisition": requisition.to_dict(),
    }
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    return hashlib.sha3_512(raw).hexdigest()


def _hydrate(row: Mapping[str, object]) -> HeadcountRequisition:
    try:
        payload = {key: row[key] for key in (
            "tenant_id", "requisition_id", "department_id", "position_title",
            "employment_type", "work_location", "headcount", "business_justification",
            "requested_by_principal_id", "status", "approval",
            "submitted_by_principal_id", "submitted_at", "revision",
            "schema", "version", "fingerprint",
        )}
        return HeadcountRequisition.from_dict(payload)
    except (KeyError, TypeError, ValueError, RequisitionError) as error:
        raise HeadcountRequisitionRegistryError("HEADCOUNT_PERSISTED_DOCUMENT_CORRUPT") from error


class HeadcountRequisitionRegistry:
    """Tenant-first immutable event history and revision-guarded current state."""

    __slots__ = ("_collection", "_events")

    def __init__(self, collection: Any, event_collection: Any) -> None:
        if collection is None or event_collection is None:
            raise HeadcountRequisitionRegistryError("HEADCOUNT_COLLECTION_REQUIRED")
        self._collection = collection
        self._events = event_collection

    @staticmethod
    def ensure_indexes(collection: Any, event_collection: Any) -> None:
        if collection is None or event_collection is None:
            raise HeadcountRequisitionRegistryError("HEADCOUNT_COLLECTION_REQUIRED")
        try:
            collection.create_index(
                [("tenant_id", ASCENDING), ("requisition_id", ASCENDING)],
                unique=True, name=IDENTITY_INDEX,
            )
            collection.create_index(
                [("tenant_id", ASCENDING), ("idempotency_key", ASCENDING)],
                unique=True, name=IDEMPOTENCY_INDEX,
            )
            event_collection.create_index(
                [("tenant_id", ASCENDING), ("event_id", ASCENDING)],
                unique=True, name=EVENT_IDENTITY_INDEX,
            )
            event_collection.create_index(
                [("tenant_id", ASCENDING), ("requisition_id", ASCENDING), ("revision", ASCENDING)],
                unique=True, name=EVENT_REVISION_INDEX,
            )
        except PyMongoError as error:
            raise HeadcountRequisitionRegistryError("HEADCOUNT_INDEX_UNAVAILABLE") from error

    def create_or_replay(
        self, requisition: HeadcountRequisition, *, idempotency_key: str,
        actor_principal_id: str, occurred_at: Any, session: Any,
    ) -> HeadcountRequisition:
        if not isinstance(requisition, HeadcountRequisition) or requisition.status is not RequisitionStatus.DRAFT:
            raise HeadcountRequisitionRegistryError("HEADCOUNT_DRAFT_REQUIRED")
        key = _exact(idempotency_key, "HEADCOUNT_IDEMPOTENCY_KEY_INVALID")
        actor = _exact(actor_principal_id, "HEADCOUNT_ACTOR_INVALID")
        tx = _session(session)
        fingerprint = _command_fingerprint(requisition, key, "CREATE")
        coordinate = {"tenant_id": requisition.tenant_id, "idempotency_key": key}
        try:
            existing = self._collection.find_one(coordinate, session=tx)
            if existing is not None:
                if existing.get("command_fingerprint") != fingerprint:
                    raise HeadcountRequisitionRegistryConflict("HEADCOUNT_DIVERGENT_CREATE_REPLAY")
                return _hydrate(existing)
            document = requisition.to_dict()
            document.update({"idempotency_key": key, "command_fingerprint": fingerprint})
            self._collection.insert_one(document, session=tx)
            self._events.insert_one({
                "tenant_id": requisition.tenant_id,
                "event_id": f"headcount:{fingerprint}",
                "requisition_id": requisition.requisition_id,
                "event_type": "HEADCOUNT_REQUISITION_CREATED",
                "actor_principal_id": actor,
                "revision": requisition.revision,
                "prior_fingerprint": None,
                "result_fingerprint": requisition.fingerprint,
                "idempotency_key": key,
                "command_fingerprint": fingerprint,
                "occurred_at": occurred_at,
                "schema": "wilsy.hr.headcount_requisition_event.v1",
            }, session=tx)
            return requisition
        except HeadcountRequisitionRegistryConflict:
            raise
        except DuplicateKeyError as error:
            raise HeadcountRequisitionRegistryConflict("HEADCOUNT_DUPLICATE_CREATE") from error
        except PyMongoError as error:
            raise HeadcountRequisitionRegistryError("HEADCOUNT_PERSISTENCE_UNAVAILABLE") from error

    def get(self, *, tenant_id: str, requisition_id: str, session: Any) -> HeadcountRequisition:
        tenant = _exact(tenant_id, "HEADCOUNT_TENANT_INVALID")
        identity = _exact(requisition_id, "HEADCOUNT_REQUISITION_ID_INVALID")
        try:
            row = self._collection.find_one(
                {"tenant_id": tenant, "requisition_id": identity}, session=_session(session),
            )
        except PyMongoError as error:
            raise HeadcountRequisitionRegistryError("HEADCOUNT_PERSISTENCE_UNAVAILABLE") from error
        if row is None:
            raise HeadcountRequisitionNotFound("HEADCOUNT_REQUISITION_NOT_FOUND")
        return _hydrate(row)

    def list_for_tenant(self, *, tenant_id: str, session: Any, limit: int = 200) -> tuple[HeadcountRequisition, ...]:
        tenant = _exact(tenant_id, "HEADCOUNT_TENANT_INVALID")
        tx = _session(session)
        if type(limit) is not int or not 1 <= limit <= 500:
            raise HeadcountRequisitionRegistryError("HEADCOUNT_LIMIT_INVALID")
        try:
            cursor = self._collection.find({"tenant_id": tenant}, session=tx).sort(
                [("revision", -1), ("requisition_id", ASCENDING)]
            ).limit(limit)
            return tuple(_hydrate(row) for row in cursor)
        except PyMongoError as error:
            raise HeadcountRequisitionRegistryError("HEADCOUNT_PERSISTENCE_UNAVAILABLE") from error

    def count_statuses_for_tenant(self, *, tenant_id: str, session: Any) -> dict[str, int]:
        """Count the full authorized tenant's requisitions, not a bounded list page.

        Reads use the caller-owned snapshot transaction. Do not infer a zero
        queue from a partial page or missing collection; failures propagate.
        """
        tenant = _exact(tenant_id, "HEADCOUNT_TENANT_INVALID")
        tx = _session(session)
        statuses = ("DRAFT", "SUBMITTED", "APPROVED", "REJECTED")
        try:
            counts = {
                status: self._collection.count_documents(
                    {"tenant_id": tenant, "status": status}, session=tx,
                )
                for status in statuses
            }
            total = self._collection.count_documents({"tenant_id": tenant}, session=tx)
        except PyMongoError as error:
            raise HeadcountRequisitionRegistryError("HEADCOUNT_PERSISTENCE_UNAVAILABLE") from error
        if any(type(value) is not int or value < 0 for value in counts.values()) or sum(counts.values()) != total:
            raise HeadcountRequisitionRegistryError("HEADCOUNT_STATUS_SUMMARY_INCONSISTENT")
        return {**counts, "total": total}

    def list_overview_page(
        self, *, tenant_id: str, session: Any,
        limit: int = 25, offset: int = 0,
    ) -> tuple[tuple[HeadcountRequisition, ...], int]:
        """Bounded exact-tenant source read with transactional total.

        The existing historical list_for_tenant contract remains unchanged.
        Pages sort by stable tenant-scoped requisition identity, preventing
        broad scans from becoming a false complete Overview.
        """
        tenant = _exact(tenant_id, "HEADCOUNT_TENANT_INVALID")
        tx = _session(session)
        if type(limit) is not int or not 1 <= limit <= 100:
            raise HeadcountRequisitionRegistryError("HEADCOUNT_LIMIT_INVALID")
        if type(offset) is not int or not 0 <= offset <= 100000:
            raise HeadcountRequisitionRegistryError("HEADCOUNT_OFFSET_INVALID")
        coordinate = {"tenant_id": tenant}
        try:
            total = self._collection.count_documents(coordinate, session=tx)
            rows = list(self._collection.find(coordinate, session=tx).sort(
                [("requisition_id", ASCENDING)]
            ).skip(offset).limit(limit))
            return tuple(_hydrate(row) for row in rows), total
        except PyMongoError as error:
            raise HeadcountRequisitionRegistryError("HEADCOUNT_PERSISTENCE_UNAVAILABLE") from error

    def replay_transition(
        self, *, tenant_id: str, idempotency_key: str,
        request_fingerprint: str, session: Any,
    ) -> HeadcountRequisition | None:
        tenant = _exact(tenant_id, "HEADCOUNT_TENANT_INVALID")
        key = _exact(idempotency_key, "HEADCOUNT_IDEMPOTENCY_KEY_INVALID")
        tx = _session(session)
        try:
            prior = self._events.find_one(
                {"tenant_id": tenant, "idempotency_key": key}, session=tx,
            )
        except PyMongoError as error:
            raise HeadcountRequisitionRegistryError("HEADCOUNT_PERSISTENCE_UNAVAILABLE") from error
        if prior is None:
            return None
        if prior.get("request_fingerprint") != request_fingerprint:
            raise HeadcountRequisitionRegistryConflict("HEADCOUNT_DIVERGENT_TRANSITION_REPLAY")
        snapshot = prior.get("result_snapshot")
        if not isinstance(snapshot, dict):
            raise HeadcountRequisitionRegistryError("HEADCOUNT_EVENT_SNAPSHOT_CORRUPT")
        return HeadcountRequisition.from_dict(snapshot)

    def transition(
        self, *, tenant_id: str, requisition_id: str,
        expected_revision: int, updated: HeadcountRequisition,
        action: str, actor_principal_id: str, idempotency_key: str,
        request_fingerprint: str, occurred_at: Any, session: Any,
    ) -> HeadcountRequisition:
        tenant = _exact(tenant_id, "HEADCOUNT_TENANT_INVALID")
        identity = _exact(requisition_id, "HEADCOUNT_REQUISITION_ID_INVALID")
        actor = _exact(actor_principal_id, "HEADCOUNT_ACTOR_INVALID")
        key = _exact(idempotency_key, "HEADCOUNT_IDEMPOTENCY_KEY_INVALID")
        tx = _session(session)
        if not isinstance(request_fingerprint, str) or len(request_fingerprint) != 128:
            raise HeadcountRequisitionRegistryError("HEADCOUNT_REQUEST_FINGERPRINT_INVALID")
        try:
            prior = self._events.find_one(
                {"tenant_id": tenant, "idempotency_key": key}, session=tx,
            )
            if prior is not None:
                if prior.get("request_fingerprint") != request_fingerprint:
                    raise HeadcountRequisitionRegistryConflict("HEADCOUNT_DIVERGENT_TRANSITION_REPLAY")
                snapshot = prior.get("result_snapshot")
                if not isinstance(snapshot, dict):
                    raise HeadcountRequisitionRegistryError("HEADCOUNT_EVENT_SNAPSHOT_CORRUPT")
                return HeadcountRequisition.from_dict(snapshot)
            current = self.get(tenant_id=tenant, requisition_id=identity, session=tx)
            if updated.tenant_id != tenant or updated.requisition_id != identity:
                raise HeadcountRequisitionRegistryConflict("HEADCOUNT_SCOPE_IMMUTABLE")
            if current.revision != expected_revision or updated.revision != expected_revision + 1:
                raise HeadcountRequisitionRegistryConflict("HEADCOUNT_REVISION_CONFLICT")
            fingerprint = _command_fingerprint(updated, key, action)
            result = self._collection.update_one(
                {"tenant_id": tenant, "requisition_id": identity, "revision": expected_revision,
                 "fingerprint": current.fingerprint},
                {"$set": updated.to_dict()},
                session=tx,
            )
            if getattr(result, "matched_count", 0) != 1:
                raise HeadcountRequisitionRegistryConflict("HEADCOUNT_REVISION_CONFLICT")
            self._events.insert_one({
                "tenant_id": tenant,
                "event_id": f"headcount:{fingerprint}",
                "requisition_id": identity,
                "event_type": f"HEADCOUNT_REQUISITION_{action}",
                "actor_principal_id": actor,
                "revision": updated.revision,
                "prior_fingerprint": current.fingerprint,
                "result_fingerprint": updated.fingerprint,
                "command_fingerprint": fingerprint,
                "request_fingerprint": request_fingerprint,
                "result_snapshot": updated.to_dict(),
                **({"decision_basis": updated.approval.decision_basis}
                  if updated.approval is not None and updated.approval.decision_basis is not None
                  else {}),
                "idempotency_key": key,
                "occurred_at": occurred_at,
                "schema": "wilsy.hr.headcount_requisition_event.v1",
            }, session=tx)
            return updated
        except HeadcountRequisitionRegistryConflict:
            raise
        except DuplicateKeyError as error:
            raise HeadcountRequisitionRegistryConflict("HEADCOUNT_DUPLICATE_TRANSITION") from error
        except PyMongoError as error:
            raise HeadcountRequisitionRegistryError("HEADCOUNT_PERSISTENCE_UNAVAILABLE") from error


__all__ = [
    "COLLECTION", "EVENT_COLLECTION", "HeadcountRequisitionRegistry",
    "HeadcountRequisitionRegistryError", "HeadcountRequisitionRegistryConflict",
    "HeadcountRequisitionNotFound",
]


# ARTIFACT: tools/eos/saas/hr/headcount_requisition_registry.py
# VERSION: v1.2.1-EXACT-TENANT-STATUS-SUMMARY
# AUTHORITY BOUNDARY: Caller-owned transaction, no IAM or employee admission authority.
# TENANT POSTURE: All current, historical and overview records bound to exact tenant.
# FAIL-CLOSED POSTURE: Invalid session, paging, source or persistence fails closed.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
