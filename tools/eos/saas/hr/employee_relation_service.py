"""WILSY OS EmployeeRelation transactional orchestration service.

TITLE: Employee Relation Service
VERSION: v1.1.0-P0-HR-RELATION-TRANSITION-ORCHESTRATION
AUTHORITY: Wilsy OS Core Governance / Python EOS
EPITOME: Bind immutable EmployeeRelation evidence to authoritative employee
         identity and orchestrate CAS-guarded lifecycle revisions and audit
         events under service-owned Mongo transactions.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/employee_relation_service.py
COLLABORATION / OWNERSHIP: WILSY OS Core Engineering / Python EOS HR.
CERTIFICATION / UPDATE DATE: 2026-12-25
CHANGELOG: v1.1.0-P0-HR-RELATION-TRANSITION-ORCHESTRATION adds a distinct
           transition command that revalidates employee/tenant binding,
           appends a CAS-guarded relation revision and event atomically,
           commits, then verifies canonical relation and audit readback.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Fail-closed; employee identity reads remain outside
                            the relation transaction and no stronger atomic
                            employee+relation observation is claimed.
TENANT BOUNDARY: Every relation lookup, employee binding, revision and event
                 uses the exact authenticated tenant supplied by the caller.
AUTHORITY BOUNDARY: The caller must authenticate and authorize the operation.
                    This service grants no IAM or HR capacity and exposes no
                    HTTP route. Initial relation evidence remains immutable.
FINANCIAL AUTHORITY BOUNDARY: No payroll, payment, release or settlement
                              authority; Kennel EOS remains exclusive.
"""

from __future__ import annotations

from typing import Any, Final, NoReturn

from pymongo.errors import PyMongoError
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.saas.domain.hr_operations import EmployeeRelation
from tools.eos.saas.domain.hr_employee_relation_transitions import (
    EmployeeRelationStatus,
    transition_employee_relation as build_relation_transition,
)
from tools.eos.saas.hr.employee_relation_registry import (
    EmployeeRelationRegistryRetryRequiredError,
    persist_relation,
)
from tools.eos.saas.hr.employee_relation_transition_registry import (
    EmployeeRelationTransitionRegistryConflictError,
    EmployeeRelationTransitionRegistryNotFoundError,
    EmployeeRelationTransitionRegistryError,
    get_current_relation,
    persist_transition,
)


VERSION: Final[str] = (
    "v1.1.0-P0-HR-RELATION-TRANSITION-ORCHESTRATION"
)

MAX_TRANSACTION_ATTEMPTS: Final[int] = 3


class EmployeeRelationServiceError(RuntimeError):
    default_code = "P0_C12E3B_SERVICE_ERROR"

    def __init__(
        self,
        code: str | None = None,
    ) -> None:
        self.code = (
            code
            or self.default_code
        )
        super().__init__(self.code)


class EmployeeRelationServiceInputError(
    EmployeeRelationServiceError
):
    default_code = (
        "P0_C12E3B_RELATION_INPUT_INVALID"
    )


class EmployeeRelationServiceDependencyError(
    EmployeeRelationServiceError
):
    default_code = (
        "P0_C12E3B_DEPENDENCY_REQUIRED"
    )


class EmployeeRelationServiceEmployeeNotFoundError(
    EmployeeRelationServiceError
):
    default_code = (
        "P0_C12E3B_EMPLOYEE_NOT_FOUND"
    )


class EmployeeRelationServiceEmployeeBindingError(
    EmployeeRelationServiceError
):
    default_code = (
        "P0_C12E3B_EMPLOYEE_BINDING_INVALID"
    )


def _raise(
    error_type: type[
        EmployeeRelationServiceError
    ],
    code: str | None = None,
) -> NoReturn:
    raise error_type(code)


def _require_dependency(
    name: str,
    value: Any,
) -> Any:
    if value is None:
        _raise(
            EmployeeRelationServiceDependencyError,
            f"P0_C12E3B_{name.upper()}_REQUIRED",
        )

    return value


def _bind_employee(
    relation: EmployeeRelation,
    employee_registry: Any,
) -> Any:
    try:
        employee = (
            employee_registry.get_employee_by_id(
                relation.employee_id,
                relation.tenant_id,
            )
        )
    except AttributeError:
        _raise(
            EmployeeRelationServiceDependencyError,
            "P0_C12E3B_EMPLOYEE_REGISTRY_INTERFACE_INVALID",
        )

    if employee is None:
        _raise(
            EmployeeRelationServiceEmployeeNotFoundError
        )

    if (
        getattr(
            employee,
            "employeeId",
            None,
        )
        != relation.employee_id
    ):
        _raise(
            EmployeeRelationServiceEmployeeBindingError,
            "P0_C12E3B_EMPLOYEE_ID_MISMATCH",
        )

    if (
        getattr(
            employee,
            "tenantId",
            None,
        )
        != relation.tenant_id
    ):
        _raise(
            EmployeeRelationServiceEmployeeBindingError,
            "P0_C12E3B_EMPLOYEE_TENANT_MISMATCH",
        )

    return employee


def record_employee_relation(
    relation: EmployeeRelation,
    *,
    employee_registry: Any,
    relation_collection: Any,
    mongo_client: Any,
    max_attempts: int = MAX_TRANSACTION_ATTEMPTS,
) -> EmployeeRelation:
    """Record one immutable employee relation."""

    if type(relation) is not EmployeeRelation:
        _raise(
            EmployeeRelationServiceInputError
        )

    employee_registry = _require_dependency(
        "employee_registry",
        employee_registry,
    )

    relation_collection = _require_dependency(
        "relation_collection",
        relation_collection,
    )

    mongo_client = _require_dependency(
        "mongo_client",
        mongo_client,
    )

    _bind_employee(
        relation,
        employee_registry,
    )

    try:
        requested_attempts = int(
            max_attempts
        )
    except (
        TypeError,
        ValueError,
    ):
        _raise(
            EmployeeRelationServiceInputError,
            "P0_C12E3B_MAX_ATTEMPTS_INVALID",
        )

    attempts = min(
        max(
            1,
            requested_attempts,
        ),
        MAX_TRANSACTION_ATTEMPTS,
    )

    for attempt in range(attempts):
        try:
            session_context = (
                mongo_client.start_session()
            )
        except AttributeError:
            _raise(
                EmployeeRelationServiceDependencyError,
                "P0_C12E3B_MONGO_CLIENT_INTERFACE_INVALID",
            )

        with session_context as session:
            try:
                session.start_transaction()
            except AttributeError:
                _raise(
                    EmployeeRelationServiceDependencyError,
                    "P0_C12E3B_SESSION_INTERFACE_INVALID",
                )

            try:
                persisted = persist_relation(
                    relation,
                    relation_collection,
                    session=session,
                )

                session.commit_transaction()

                return persisted

            except (
                EmployeeRelationRegistryRetryRequiredError
            ):
                if getattr(
                    session,
                    "in_transaction",
                    False,
                ):
                    session.abort_transaction()

                if (
                    attempt + 1
                    >= attempts
                ):
                    raise

            except Exception:
                if getattr(
                    session,
                    "in_transaction",
                    False,
                ):
                    session.abort_transaction()

                raise

    raise (
        EmployeeRelationRegistryRetryRequiredError()
    )




class EmployeeRelationServiceConflictError(EmployeeRelationServiceError):
    """The requested relation revision is stale or already consumed."""

    default_code = "P0_HR_RELATION_TRANSITION_CONFLICT"


class EmployeeRelationServicePersistenceError(EmployeeRelationServiceError):
    """A transition transaction or canonical readback failed."""

    default_code = "P0_HR_RELATION_TRANSITION_PERSISTENCE_UNAVAILABLE"


def apply_employee_relation_transition(
    tenant_id: str,
    relation_id: str,
    *,
    target_status: EmployeeRelationStatus | str,
    expected_revision: int,
    expected_fingerprint: str,
    event_id: str,
    actor_principal_id: str,
    reason: str,
    occurred_at: Any,
    employee_registry: Any,
    relation_collection: Any,
    revision_collection: Any,
    event_collection: Any,
    mongo_client: Any,
    employee_response: str | None = None,
    hearing_date: Any = None,
    outcome: str | None = None,
) -> tuple[EmployeeRelation, int]:
    """Apply one caller-authorized CAS transition and verify committed readback.

    PyMongo with_transaction owns whole-transaction retries for transient
    transaction errors and commit-result retries. The fresh read transaction
    independently verifies the committed relation and complete event chain.
    EmployeeRegistry does not accept a caller session, so employee binding is
    revalidated inside the transaction but is not claimed to be atomic with
    the separate employee source.
    """
    for name, dependency in (
        ("employee_registry", employee_registry),
        ("relation_collection", relation_collection),
        ("revision_collection", revision_collection),
        ("event_collection", event_collection),
        ("mongo_client", mongo_client),
    ):
        _require_dependency(name, dependency)

    if not isinstance(tenant_id, str) or not tenant_id.strip():
        _raise(EmployeeRelationServiceInputError, "P0_HR_RELATION_TENANT_REQUIRED")
    if not isinstance(relation_id, str) or not relation_id.strip():
        _raise(EmployeeRelationServiceInputError, "P0_HR_RELATION_ID_REQUIRED")
    if type(expected_revision) is not int or expected_revision < 1:
        _raise(EmployeeRelationServiceInputError, "P0_HR_RELATION_REVISION_INVALID")

    try:
        with mongo_client.start_session() as session:
            def apply(session: Any) -> Any:
                current, current_revision = get_current_relation(
                    tenant_id,
                    relation_id,
                    relation_collection,
                    revision_collection,
                    event_collection,
                    session=session,
                )
                if (
                    current_revision != expected_revision
                    or current.fingerprint != expected_fingerprint
                ):
                    raise EmployeeRelationServiceConflictError(
                        "P0_HR_RELATION_TRANSITION_REVISION_CONFLICT"
                    )
                _bind_employee(current, employee_registry)
                proposal = build_relation_transition(
                    current,
                    target_status=target_status,
                    expected_revision=expected_revision,
                    expected_fingerprint=expected_fingerprint,
                    event_id=event_id,
                    actor_principal_id=actor_principal_id,
                    reason=reason,
                    occurred_at=occurred_at,
                    employee_response=employee_response,
                    hearing_date=hearing_date,
                    outcome=outcome,
                )
                persist_transition(
                    proposal.relation,
                    proposal.event,
                    relation_collection,
                    revision_collection,
                    event_collection,
                    session=session,
                )
                return proposal

            proposal = session.with_transaction(
                apply,
                read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority", j=True),
                read_preference=ReadPreference.PRIMARY,
            )

        # A fresh session proves committed canonical state and the full audit chain.
        with mongo_client.start_session() as read_session:
            def readback_transaction(session: Any) -> tuple[EmployeeRelation, int]:
                return get_current_relation(
                    tenant_id,
                    relation_id,
                    relation_collection,
                    revision_collection,
                    event_collection,
                    session=session,
                )

            readback, readback_revision = read_session.with_transaction(
                readback_transaction,
                read_concern=ReadConcern("majority"),
                read_preference=ReadPreference.PRIMARY,
            )

        if (
            readback_revision != expected_revision + 1
            or readback.fingerprint != proposal.relation.fingerprint
        ):
            _raise(
                EmployeeRelationServicePersistenceError,
                "P0_HR_RELATION_TRANSITION_READBACK_MISMATCH",
            )
        return readback, readback_revision

    except EmployeeRelationTransitionRegistryConflictError as error:
        raise EmployeeRelationServiceConflictError(
            "P0_HR_RELATION_TRANSITION_REVISION_CONFLICT"
        ) from error
    except EmployeeRelationServiceError:
        raise
    except EmployeeRelationTransitionRegistryNotFoundError as error:
        raise EmployeeRelationServiceEmployeeNotFoundError(
            "P0_HR_RELATION_TRANSITION_RELATION_NOT_FOUND"
        ) from error
    except EmployeeRelationTransitionRegistryError as error:
        raise EmployeeRelationServicePersistenceError(
            "P0_HR_RELATION_TRANSITION_REGISTRY_UNAVAILABLE"
        ) from error
    except PyMongoError as error:
        raise EmployeeRelationServicePersistenceError(
            "P0_HR_RELATION_TRANSITION_MONGO_UNAVAILABLE"
        ) from error
    except (TypeError, ValueError) as error:
        raise EmployeeRelationServiceInputError(
            "P0_HR_RELATION_TRANSITION_INPUT_INVALID"
        ) from error


class EmployeeRelationService:
    record_employee_relation = staticmethod(record_employee_relation)
    apply_employee_relation_transition = staticmethod(
        apply_employee_relation_transition
    )


__all__ = [
    "MAX_TRANSACTION_ATTEMPTS",
    "VERSION",
    "EmployeeRelationService",
    "EmployeeRelationServiceDependencyError",
    "EmployeeRelationServiceEmployeeBindingError",
    "EmployeeRelationServiceEmployeeNotFoundError",
    "EmployeeRelationServiceError",
    "EmployeeRelationServiceInputError",
    "EmployeeRelationServiceConflictError",
    "EmployeeRelationServicePersistenceError",
    "apply_employee_relation_transition",
    "record_employee_relation",
]

# ARTIFACT: WILSY OS SOVEREIGN EMPLOYEE RELATION SERVICE
# VERSION: v1.1.0-P0-HR-RELATION-TRANSITION-ORCHESTRATION
# AUTHORITY BOUNDARY: Caller-authorized orchestration; no permission grant.
# TENANT POSTURE: Exact tenant and employee binding required for every transition.
# FAIL-CLOSED POSTURE: Stale CAS, failed persistence and failed readback are rejected.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS remains exclusive.
# END OF WILSY OS SOVEREIGN ARTIFACT
