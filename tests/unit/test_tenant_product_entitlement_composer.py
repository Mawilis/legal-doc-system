"""Direct certificate for the D22B3 tenant-product entitlement composer.

TITLE: Tenant Product Entitlement Composer Direct Certificate
VERSION: v1.3.0-FOUNDER-POS-ENTITLEMENT-CERT
AUTHORITY: Wilsy OS Core Governance
EPITOME: Certify deterministic lineage, canonical commercial proof, derived
         evidence, lifecycle replay/closure and caller transaction ownership.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_tenant_product_entitlement_composer.py
COLLABORATION / OWNERSHIP: Bounded dependency doubles exercise D22B3 composition;
                            real Mongo is certified separately.
CERTIFICATION / UPDATE DATE: 2026-10-09
CHANGELOG: v1.3.0-FOUNDER-POS-ENTITLEMENT-CERT certifies exact Founder POS internal-use exception, ordinary pos.core feature gate, and non-Founder denial.
CHANGELOG: v1.3.0-FOUNDER-POS-ENTITLEMENT-CERT certifies exact Founder POS exception, ordinary POS feature gate, and non-Founder denial.
           v1.2.0-FOUNDER-HR-ENTITLEMENT-CERT certifies exact Founder HR exception, ordinary HR feature gate, and non-Founder denial.
           v1.1.0-PROJECTS-FOUNDER-INTERNAL-ENTITLEMENT-CERT proves exact-Founder-only Projects internal-use entitlement composition and ordinary tenant feature enforcement.
           v1.0.0-D22B3-TENANT-PRODUCT-ENTITLEMENT-COMPOSER-CERT establishes
           adversarial coverage for all positive, replay and fail-closed paths.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2; ISO 27001.
SECURITY / PRIVACY POSTURE: Synthetic tenants and evidence only.
TENANT BOUNDARY: Every fake read records exact tenant and caller session.
AUTHORITY BOUNDARY: Direct composer semantics only; no external mutation.
FINANCIAL AUTHORITY BOUNDARY: None; Kennel EOS remains exclusive.
"""
from __future__ import annotations

import ast
from dataclasses import FrozenInstanceError, replace
from datetime import datetime, timedelta, timezone
import inspect
import re
from typing import Any

import pytest

from tools.eos.saas.domain.subscription import (
    BillingFrequency,
    PlanTiers,
    SubscriptionEntity,
    SubscriptionStatus,
)
from tools.eos.saas.domain.tenant_product_entitlement import (
    TenantProductEntitlement,
    TenantProductEntitlementState,
    create_tenant_product_entitlement,
)
from tools.eos.saas.entitlement import tenant_product_entitlement_composer as composer
from tools.eos.saas.entitlement.product_catalogue import TenantProductId
from tools.eos.saas.entitlement.tenant_product_entitlement_registry import (
    TenantProductEntitlementPersistenceOutcome,
    TenantProductEntitlementPersistenceResult,
    TenantProductEntitlementRegistryNotFoundError,
)


NOW = datetime(2026, 10, 9, 10, 0, tzinfo=timezone.utc)


class Session:
    """Minimal caller-owned active transaction marker."""

    def __init__(self, active: bool = True) -> None:
        self.in_transaction = active


def subscription(
    *,
    tenant_id: str = "tenant-a",
    subscription_id: str = "subscription-a",
    features: tuple[str, ...] = ("legal.core",),
    status: SubscriptionStatus = SubscriptionStatus.ACTIVE,
    plan_id: str = "plan-a",
    catalogue_version: int = 1,
    period_end: datetime | None = None,
    amount: float = 100.0,
    billing_mode: str = "PLATFORM",
) -> SubscriptionEntity:
    """Build canonical immutable subscription evidence."""
    return SubscriptionEntity(
        tenant_id=tenant_id,
        plan_id=plan_id,
        plan=PlanTiers.PROFESSIONAL,
        amount=amount,
        currency="ZAR",
        billing_frequency=BillingFrequency.MONTHLY,
        start_date=NOW,
        current_period_start=NOW,
        current_period_end=period_end or NOW + timedelta(days=30),
        idempotency_key=f"idempotency-{subscription_id}",
        subscription_id=subscription_id,
        plan_features=features,
        plan_catalogue_version=catalogue_version,
        status=status,
        billing_mode=billing_mode,
        seal_nonce=f"seal-{subscription_id}",
    )


class Registry:
    """Exact SubscriptionRegistry list seam double."""

    items: tuple[SubscriptionEntity, ...] = ()
    calls: list[tuple[str | None, object, object]] = []

    @classmethod
    def list_entities(
        cls,
        tenant_id_header: str | None = None,
        *,
        collection: object = None,
        session: object = None,
    ) -> tuple[SubscriptionEntity, ...]:
        cls.calls.append((tenant_id_header, collection, session))
        return cls.items


def invoke(**changes: object) -> composer.TenantProductEntitlementCompositionResult:
    """Invoke the public composer with explicit inert collection sentinels."""
    values: dict[str, Any] = {
        "tenant_id": "tenant-a",
        "product_id": TenantProductId.LEGAL_OPERATIONS,
        "occurred_at": NOW,
        "subscription_collection": object(),
        "entitlement_history_collection": object(),
        "entitlement_current_collection": object(),
        "session": Session(),
        "subscription_registry": Registry,
    }
    values.update(changes)
    return composer.compose_tenant_product_entitlement(**values)


def install_flow(
    monkeypatch: pytest.MonkeyPatch,
    *,
    current: TenantProductEntitlement | None = None,
) -> list[tuple[str, object]]:
    """Install bounded D22B2 doubles and return recorded mutations."""
    calls: list[tuple[str, object]] = []

    def get(*_: object, **__: object) -> TenantProductEntitlement:
        if current is None:
            raise TenantProductEntitlementRegistryNotFoundError()
        return current

    def create(
        value: TenantProductEntitlement,
        *_: object,
        **__: object,
    ) -> TenantProductEntitlementPersistenceResult:
        calls.append(("create", value))
        return TenantProductEntitlementPersistenceResult(
            TenantProductEntitlementPersistenceOutcome.CREATED,
            value,
        )

    def activate(*_: object, **kwargs: object) -> TenantProductEntitlementPersistenceResult:
        calls.append(("transition", dict(kwargs)))
        base = current
        if base is None:
            base = calls[0][1]
        assert isinstance(base, TenantProductEntitlement)
        transitioned = base.transition(
            TenantProductEntitlementState.ACTIVE,
            expected_revision=base.lifecycle_revision,
            evidence_reference=str(kwargs["evidence_reference"]),
            evidence_fingerprint=str(kwargs["evidence_fingerprint"]),
            occurred_at=kwargs["occurred_at"],  # type: ignore[arg-type]
        )
        return TenantProductEntitlementPersistenceResult(
            TenantProductEntitlementPersistenceOutcome.TRANSITIONED,
            transitioned,
        )

    monkeypatch.setattr(composer, "get_current", get)
    monkeypatch.setattr(composer, "create_or_replay", create)
    monkeypatch.setattr(composer, "transition", activate)
    return calls


def test_deterministic_entitlement_identity_contract() -> None:
    """Exact tenant/product canonical JSON produces stable lowercase SHA3 ID."""
    first = composer.derive_tenant_product_entitlement_id(
        "tenant-a", TenantProductId.LEGAL_OPERATIONS
    )
    assert first.startswith("tpe-")
    assert re.fullmatch(r"tpe-[0-9a-f]{128}", first)
    assert first == composer.derive_tenant_product_entitlement_id(
        "tenant-a", TenantProductId.LEGAL_OPERATIONS
    )
    assert first != composer.derive_tenant_product_entitlement_id(
        "tenant-b", TenantProductId.LEGAL_OPERATIONS
    )
    assert first != composer.derive_tenant_product_entitlement_id(
        "tenant-a", TenantProductId.CRM
    )


def test_public_composer_has_no_entitlement_or_subscription_identity_injection() -> None:
    """Caller supplies neither entitlement ID nor selected subscription ID."""
    parameters = inspect.signature(
        composer.compose_tenant_product_entitlement
    ).parameters
    assert "entitlement_id" not in parameters
    assert "subscription_id" not in parameters
    with pytest.raises(TypeError):
        invoke(entitlement_id="caller-injected")


@pytest.mark.parametrize(
    ("product_id", "feature_id"),
    [
        (TenantProductId.LEGAL_OPERATIONS, "legal.core"),
        (TenantProductId.BILLING, "billing.core"),
        (TenantProductId.CRM, "crm.core"),
        (TenantProductId.HR, "hr.core"),
        (TenantProductId.POS, "pos.core"),
    ],
)
def test_every_mapped_product_composes_only_from_its_exact_plan_feature(
    monkeypatch: pytest.MonkeyPatch, product_id: TenantProductId, feature_id: str,
) -> None:
    """All four product entitlements use their exact feature and durable lifecycle."""
    Registry.items = (subscription(features=(feature_id,)),)
    calls = install_flow(monkeypatch)
    result = invoke(product_id=product_id)
    assert result.entitlement.product_id is product_id
    assert result.entitlement.lifecycle_state is TenantProductEntitlementState.ACTIVE
    assert result.entitlement.lifecycle_revision == 1
    assert calls[0][0] == "create"
    assert calls[1][0] == "transition"


@pytest.mark.parametrize(
    ("items", "code"),
    [
        ((), "D22B3_ACTIVE_SUBSCRIPTION_NOT_FOUND"),
        (
            (subscription(subscription_id="one"), subscription(subscription_id="two")),
            "D22B3_ACTIVE_SUBSCRIPTION_AMBIGUOUS",
        ),
        (
            (subscription(features=("other.feature",)),),
            "D22B3_COMMERCIAL_FEATURE_ABSENT",
        ),
    ],
)
def test_invalid_commercial_cardinality_or_feature_causes_no_writes(
    monkeypatch: pytest.MonkeyPatch,
    items: tuple[SubscriptionEntity, ...],
    code: str,
) -> None:
    """Zero/multiple ACTIVE or missing legal.core reject before D22B2 access."""
    Registry.items = items
    monkeypatch.setattr(
        composer,
        "get_current",
        lambda *_args, **_kwargs: pytest.fail("entitlement read occurred"),
    )
    with pytest.raises(composer.TenantProductEntitlementComposerError) as raised:
        invoke()
    assert raised.value.code == code


def test_exact_zero_rated_founder_subscription_composes_legal_without_plan_feature(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Exact perpetual platform Founder binding independently grants Legal."""
    Registry.items = (
        subscription(
            tenant_id="WILSYTENANT-4CD2FZ4O",
            subscription_id="WILSYSUB-93455E4E",
            plan_id="WILSYPLAN-37B8164F",
            features=("tenant.branding",),
            period_end=NOW - timedelta(days=29),
            amount=0.0,
            billing_mode="PLATFORM",
        ),
    )
    calls = install_flow(monkeypatch)
    result = invoke(tenant_id="WILSYTENANT-4CD2FZ4O")
    assert result.outcome is composer.TenantProductEntitlementCompositionOutcome.COMPOSED
    assert result.entitlement.lifecycle_state is TenantProductEntitlementState.ACTIVE
    assert calls[0][0] == "create"
    assert calls[1][0] == "transition"



def test_exact_founder_subscription_composes_projects_as_internal_use(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The canonical Founder term can issue only an explicit Projects entitlement."""
    Registry.items = (
        subscription(
            tenant_id="WILSYTENANT-4CD2FZ4O",
            subscription_id="WILSYSUB-93455E4E",
            plan_id="WILSYPLAN-37B8164F",
            features=("tenant.branding",),
            period_end=NOW - timedelta(days=29),
            amount=0.0,
            billing_mode="PLATFORM",
        ),
    )
    captured: list[str] = []
    original = composer._evidence

    def evidence(*args: Any, **kwargs: Any) -> tuple[str, str, str, str]:
        captured.append(str(args[6]))
        return original(*args, **kwargs)

    monkeypatch.setattr(composer, "_evidence", evidence)
    calls = install_flow(monkeypatch)
    result = invoke(
        tenant_id="WILSYTENANT-4CD2FZ4O",
        product_id=TenantProductId.PROJECTS,
    )
    assert result.outcome is composer.TenantProductEntitlementCompositionOutcome.COMPOSED
    assert result.entitlement.lifecycle_state is TenantProductEntitlementState.ACTIVE
    assert result.entitlement.product_id is TenantProductId.PROJECTS
    assert result.entitlement.source_evidence_reference.startswith(
        "tpe-source:WILSYSUB-93455E4E:PROJECTS:"
    )
    assert captured == ["PLATFORM_FOUNDER_INTERNAL_USE"]
    assert [call[0] for call in calls] == ["create", "transition"]


def test_exact_perpetual_founder_hr_internal_entitlement(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Exact Founder R0 may issue HR using existing canonical evidence."""
    Registry.items = (
        subscription(
            tenant_id="WILSYTENANT-4CD2FZ4O",
            subscription_id="WILSYSUB-93455E4E",
            plan_id="WILSYPLAN-37B8164F",
            features=("tenant.branding",),
            period_end=NOW - timedelta(days=29),
            amount=0.0,
            billing_mode="PLATFORM",
        ),
    )
    kinds: list[str] = []
    original = composer._evidence

    def capture(*args: Any, **kwargs: Any) -> tuple[str, str, str, str]:
        kinds.append(str(args[6]))
        return original(*args, **kwargs)

    monkeypatch.setattr(composer, "_evidence", capture)
    calls = install_flow(monkeypatch)
    result = invoke(
        tenant_id="WILSYTENANT-4CD2FZ4O",
        product_id=TenantProductId.HR,
    )
    assert result.outcome is composer.TenantProductEntitlementCompositionOutcome.COMPOSED
    assert result.entitlement.product_id is TenantProductId.HR
    assert result.entitlement.lifecycle_state is TenantProductEntitlementState.ACTIVE
    assert kinds == ["PLATFORM_FOUNDER_INTERNAL_USE"]
    assert [item[0] for item in calls] == ["create", "transition"]


def test_exact_perpetual_founder_pos_internal_entitlement(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Only the exact canonical Founder subscription composes internal POS use."""
    Registry.items = (
        subscription(
            tenant_id="WILSYTENANT-4CD2FZ4O",
            subscription_id="WILSYSUB-93455E4E",
            plan_id="WILSYPLAN-37B8164F",
            features=("tenant.branding",),
            period_end=NOW - timedelta(days=29),
            amount=0.0,
            billing_mode="PLATFORM",
        ),
    )
    kinds: list[str] = []
    original = composer._evidence

    def capture(*args: Any, **kwargs: Any) -> tuple[str, str, str, str]:
        kinds.append(str(args[6]))
        return original(*args, **kwargs)

    monkeypatch.setattr(composer, "_evidence", capture)
    calls = install_flow(monkeypatch)
    result = invoke(
        tenant_id="WILSYTENANT-4CD2FZ4O",
        product_id=TenantProductId.POS,
    )
    assert result.outcome is composer.TenantProductEntitlementCompositionOutcome.COMPOSED
    assert result.entitlement.product_id is TenantProductId.POS
    assert result.entitlement.lifecycle_state is TenantProductEntitlementState.ACTIVE
    assert kinds == ["PLATFORM_FOUNDER_INTERNAL_USE"]
    assert [item[0] for item in calls] == ["create", "transition"]


def test_ordinary_pos_without_feature_denied_before_entitlement_read(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Ordinary tenants cannot inherit internal POS entitlement from zero price."""
    Registry.items = (subscription(features=("tenant.branding",), amount=0.0),)
    monkeypatch.setattr(
        composer,
        "get_current",
        lambda *_args, **_kwargs: pytest.fail("unexpected entitlement read"),
    )
    with pytest.raises(composer.TenantProductEntitlementComposerCommercialError) as err:
        invoke(product_id=TenantProductId.POS)
    assert err.value.code == "D22B3_COMMERCIAL_FEATURE_ABSENT"


def test_ordinary_hr_without_feature_denied_before_entitlement_read(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A zero-priced non-Founder tenant cannot inherit HR access."""
    Registry.items = (subscription(features=("tenant.branding",), amount=0.0),)
    monkeypatch.setattr(
        composer,
        "get_current",
        lambda *_args, **_kwargs: pytest.fail("unexpected entitlement read"),
    )
    with pytest.raises(composer.TenantProductEntitlementComposerCommercialError) as err:
        invoke(product_id=TenantProductId.HR)
    assert err.value.code == "D22B3_COMMERCIAL_FEATURE_ABSENT"


def test_ordinary_hr_with_plan_feature_compose(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Paying HR customers retain the PLAN_FEATURE authority path."""
    Registry.items = (subscription(features=("hr.core",)),)
    kinds: list[str] = []
    original = composer._evidence

    def capture(*args: Any, **kwargs: Any) -> tuple[str, str, str, str]:
        kinds.append(str(args[6]))
        return original(*args, **kwargs)

    monkeypatch.setattr(composer, "_evidence", capture)
    install_flow(monkeypatch)
    result = invoke(product_id=TenantProductId.HR)
    assert result.entitlement.product_id is TenantProductId.HR
    assert kinds == ["PLAN_FEATURE"]


def test_non_founder_projects_requires_projects_plan_feature(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """An ordinary tenant cannot borrow the internal Founder exception."""
    Registry.items = (subscription(features=("tenant.branding",)),)
    monkeypatch.setattr(
        composer,
        "get_current",
        lambda *_args, **_kwargs: pytest.fail("entitlement read occurred"),
    )
    with pytest.raises(composer.TenantProductEntitlementComposerCommercialError) as raised:
        invoke(product_id=TenantProductId.PROJECTS)
    assert raised.value.code == "D22B3_COMMERCIAL_FEATURE_ABSENT"


def test_exact_founder_subscription_wins_over_expired_active_legacy_row(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Expired ACTIVE legacy rows do not create false subscription ambiguity."""
    Registry.items = (
        subscription(
            tenant_id="WILSYTENANT-4CD2FZ4O",
            subscription_id="WILSYSUB-93455E4E",
            plan_id="WILSYPLAN-37B8164F",
            features=("tenant.branding",),
            period_end=NOW - timedelta(days=29),
            amount=0.0,
            billing_mode="PLATFORM",
        ),
        subscription(
            tenant_id="WILSYTENANT-4CD2FZ4O",
            subscription_id="legacy-expired-active",
            plan_id="legacy-plan",
            features=("other.feature",),
            period_end=NOW - timedelta(days=30),
            amount=299.0,
            billing_mode="PLATFORM",
        ),
    )
    calls = install_flow(monkeypatch)
    result = invoke(tenant_id="WILSYTENANT-4CD2FZ4O")
    assert result.outcome is composer.TenantProductEntitlementCompositionOutcome.COMPOSED
    assert result.entitlement.lifecycle_state is TenantProductEntitlementState.ACTIVE
    assert len(calls) == 2
    assert result.entitlement.source_evidence_reference.startswith(
        "tpe-source:WILSYSUB-93455E4E:LEGAL_OPERATIONS:"
    )


def test_founder_exception_does_not_apply_to_another_tenant(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Zero price and branding feature cannot impersonate platform Founder."""
    Registry.items = (
        subscription(
            tenant_id="tenant-impostor",
            subscription_id="WILSYSUB-93455E4E",
            plan_id="WILSYPLAN-37B8164F",
            features=("tenant.branding",),
            period_end=NOW - timedelta(days=29),
            amount=0.0,
            billing_mode="PLATFORM",
        ),
    )
    monkeypatch.setattr(
        composer,
        "get_current",
        lambda *_args, **_kwargs: pytest.fail("entitlement read occurred"),
    )
    with pytest.raises(composer.TenantProductEntitlementComposerCommercialError) as raised:
        invoke(tenant_id="tenant-impostor")
    assert raised.value.code == "D22B3_SUBSCRIPTION_TERM_INELIGIBLE"


def test_expired_active_commercial_subscription_rejects_before_entitlement_reads(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """ACTIVE status cannot extend ordinary commercial access past its term."""
    Registry.items = (subscription(period_end=NOW - timedelta(seconds=1)),)
    monkeypatch.setattr(
        composer,
        "get_current",
        lambda *_args, **_kwargs: pytest.fail("entitlement read occurred"),
    )
    with pytest.raises(composer.TenantProductEntitlementComposerCommercialError) as raised:
        invoke()
    assert raised.value.code == "D22B3_SUBSCRIPTION_TERM_INELIGIBLE"


def test_invalid_canonical_subscription_proof_rejects_before_writes(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A SHA3-shaped but non-canonical proof cannot authorize composition."""
    Registry.items = (replace(subscription(), proof_hash="f" * 128),)
    monkeypatch.setattr(
        composer,
        "get_current",
        lambda *_args, **_kwargs: pytest.fail("entitlement read occurred"),
    )
    with pytest.raises(composer.TenantProductEntitlementComposerCommercialError) as raised:
        invoke()
    assert raised.value.code == "D22B3_SUBSCRIPTION_PROOF_INVALID"


def test_no_current_creates_pending_then_activates_with_server_evidence(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Exact commercial proof yields revision zero then ACTIVE revision one."""
    Registry.items = (subscription(),)
    calls = install_flow(monkeypatch)
    result = invoke()
    assert result.outcome is composer.TenantProductEntitlementCompositionOutcome.COMPOSED
    assert result.creation_outcome is TenantProductEntitlementPersistenceOutcome.CREATED
    assert result.activation_outcome is TenantProductEntitlementPersistenceOutcome.TRANSITIONED
    assert result.entitlement.lifecycle_state is TenantProductEntitlementState.ACTIVE
    assert result.entitlement.lifecycle_revision == 1
    pending = calls[0][1]
    assert isinstance(pending, TenantProductEntitlement)
    assert pending.lifecycle_state is TenantProductEntitlementState.PENDING_SOURCE
    assert pending.entitlement_id == composer.derive_tenant_product_entitlement_id(
        "tenant-a", TenantProductId.LEGAL_OPERATIONS
    )
    transition_call = calls[1][1]
    assert isinstance(transition_call, dict)
    assert transition_call["occurred_at"] == NOW
    assert pending.source_evidence_fingerprint != transition_call["evidence_fingerprint"]
    assert pending.source_evidence_reference.startswith("tpe-source:subscription-a:")
    assert str(transition_call["evidence_reference"]).startswith(
        "tpe-activation:subscription-a:"
    )


def test_subscription_coordinates_change_evidence_not_lineage(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Subscription/plan proof changes cannot fork tenant-product identity."""
    captured: list[TenantProductEntitlement] = []
    for item in (
        subscription(subscription_id="one", plan_id="plan-one", catalogue_version=1),
        subscription(subscription_id="two", plan_id="plan-two", catalogue_version=2),
    ):
        Registry.items = (item,)
        calls = install_flow(monkeypatch)
        invoke()
        pending = calls[0][1]
        assert isinstance(pending, TenantProductEntitlement)
        captured.append(pending)
    assert captured[0].entitlement_id == captured[1].entitlement_id
    assert captured[0].source_evidence_fingerprint != captured[1].source_evidence_fingerprint


def test_exact_pending_is_activated_without_second_create(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Exact pending currentness advances through its own current revision."""
    Registry.items = (subscription(),)
    initial_calls = install_flow(monkeypatch)
    invoke()
    pending = initial_calls[0][1]
    assert isinstance(pending, TenantProductEntitlement)
    calls = install_flow(monkeypatch, current=pending)
    result = invoke()
    assert [name for name, _ in calls] == ["transition"]
    assert result.outcome is composer.TenantProductEntitlementCompositionOutcome.PENDING_ACTIVATED


def test_exact_active_is_zero_write_replay(monkeypatch: pytest.MonkeyPatch) -> None:
    """Exact ACTIVE currentness returns replay without illegal ACTIVE transition."""
    Registry.items = (subscription(),)
    first_calls = install_flow(monkeypatch)
    active = invoke().entitlement
    calls = install_flow(monkeypatch, current=active)
    result = invoke()
    assert calls == []
    assert result.exact_active_replay is True
    assert result.outcome is composer.TenantProductEntitlementCompositionOutcome.ACTIVE_REPLAY


@pytest.mark.parametrize(
    "state",
    [TenantProductEntitlementState.SUSPENDED, TenantProductEntitlementState.REVOKED],
)
def test_terminal_lifecycle_cannot_be_resurrected(
    monkeypatch: pytest.MonkeyPatch,
    state: TenantProductEntitlementState,
) -> None:
    """Suspended and revoked lineages reject without creating a second ID."""
    Registry.items = (subscription(),)
    first_calls = install_flow(monkeypatch)
    active = invoke().entitlement
    terminal = active.transition(
        state,
        expected_revision=1,
        evidence_reference=f"terminal-{state.value}",
        evidence_fingerprint="f" * 128,
        occurred_at=NOW,
    )
    calls = install_flow(monkeypatch, current=terminal)
    with pytest.raises(composer.TenantProductEntitlementComposerConflictError):
        invoke()
    assert calls == []


def test_divergent_pending_and_active_evidence_reject(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Source or activation drift can never be hidden as replay success."""
    Registry.items = (subscription(),)
    first_calls = install_flow(monkeypatch)
    active = invoke().entitlement
    pending = first_calls[0][1]
    assert isinstance(pending, TenantProductEntitlement)
    divergent_pending = replace(
        pending,
        source_evidence_reference="different-source",
        fingerprint="",
    )
    install_flow(monkeypatch, current=divergent_pending)
    with pytest.raises(composer.TenantProductEntitlementComposerConflictError) as source:
        invoke()
    assert source.value.code == "D22B3_CURRENT_SOURCE_DIVERGENCE"
    divergent_active = replace(
        active,
        activation_evidence_reference="different-activation",
        fingerprint="",
    )
    install_flow(monkeypatch, current=divergent_active)
    with pytest.raises(composer.TenantProductEntitlementComposerConflictError) as activation:
        invoke()
    assert activation.value.code == "D22B3_ACTIVE_ACTIVATION_DIVERGENCE"


def test_time_and_transaction_fail_before_authoritative_reads() -> None:
    """Naive time and inactive transaction never reach subscription authority."""
    Registry.items = (subscription(),)
    Registry.calls = []
    with pytest.raises(composer.TenantProductEntitlementComposerTransactionRequiredError):
        invoke(session=Session(False))
    with pytest.raises(composer.TenantProductEntitlementComposerInputError):
        invoke(occurred_at=NOW.replace(tzinfo=None))
    assert Registry.calls == []


def test_transaction_is_propagated_and_never_owned(monkeypatch: pytest.MonkeyPatch) -> None:
    """Exact caller session reaches subscription and D22B2 without lifecycle APIs."""
    Registry.items = (subscription(),)
    Registry.calls = []
    session = Session()
    install_flow(monkeypatch)
    invoke(session=session)
    assert Registry.calls[0][2] is session
    source = inspect.getsource(composer)
    assert "start_transaction(" not in source
    assert "commit_transaction(" not in source
    assert "abort_transaction(" not in source
    assert "datetime.now(" not in source


def test_source_imports_exclude_forbidden_authorities_and_result_is_immutable() -> None:
    """No classification, IAM, router/client, payment or reconciliation dependency."""
    tree = ast.parse(inspect.getsource(composer))
    modules = {
        node.module or ""
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom)
    }
    forbidden = ("business_classification", "iam", "router", "client", "payment")
    assert all(part not in module.casefold() for module in modules for part in forbidden)
    assert "reconcile" not in set(composer.__all__)
    Registry.items = (subscription(),)
    value = composer.TenantProductEntitlementCompositionResult(
        composer.TenantProductEntitlementCompositionOutcome.ACTIVE_REPLAY,
        create_tenant_product_entitlement(
            tenant_id="tenant-a",
            entitlement_id="entitlement-a",
            product_id=TenantProductId.LEGAL_OPERATIONS,
            source_evidence_reference="source",
            source_evidence_fingerprint="a" * 128,
        ),
        None,
        None,
        True,
    )
    with pytest.raises(FrozenInstanceError):
        value.exact_active_replay = False  # type: ignore[misc]


# ARTIFACT: test_tenant_product_entitlement_composer.py
# VERSION: v1.3.0-FOUNDER-POS-ENTITLEMENT-CERT
# AUTHORITY BOUNDARY: direct composer behavior only; no external commercial, IAM, route or financial authority
# TENANT POSTURE: synthetic exact-tenant dependency calls only
# FAIL-CLOSED POSTURE: cardinality, proof, evidence divergence, terminal lifecycle and transaction absence reject
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively
# END OF WILSY OS SOVEREIGN ARTIFACT
