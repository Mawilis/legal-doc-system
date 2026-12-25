"""WILSY OS authoritative MFA router certificate.

TITLE: Authentication Router Authoritative MFA Certificate
VERSION: v1.6.5-EXPLICIT-DISCOVERED-TENANT-BOUNDARY
AUTHORITY: Wilsy OS Core Governance
EPITOME: Certifies exact setup, reconciliation, verification, persistence, and
         bounded tenant-discovery behavior without a live database.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_auth_router_authoritative_mfa.py
COLLABORATION / OWNERSHIP: Exercises tools.eos.api.auth_router with deterministic
                           registry and tenant doubles.
CERTIFICATION / UPDATE DATE: 2026-09-17
CHANGELOG:
  v1.6.5-EXPLICIT-DISCOVERED-TENANT-BOUNDARY — Supplies the tenant binding produced by the preceding organization-discovery step to direct login and MFA tests; rate-limit persistence remains independently isolated.
  v1.6.3-HTTP-REQUEST-READINESS-PYRIGHT-CERT — Types loopback request doubles as ASGI Request and supplies the required request context to direct login tests; no auth behavior is bypassed.
  v1.6.2-TENANT-REGISTRY-READINESS-CERT — Includes the canonical tenants collection in the empty-match readiness probe contract, reflecting login's tenant hydration dependency.
  v1.6.1-LOOPBACK-ONLY-AUTH-READINESS-CERT — Corrects the direct-call test harness to provide a loopback Request projection for every readiness invocation.
  v1.6.0-LOOPBACK-ONLY-AUTH-READINESS-CERT — Certifies that the unauthenticated startup readiness route is available only to loopback callers and remains hidden from remote callers.
  v1.5.0-AUTH-COLLECTION-READINESS-CERT — Certifies that auth readiness checks the canonical users and otp_secrets collection read permissions using empty _id predicates, without selecting or projecting tenant data.
  v1.4.0-LOGIN-PERSISTENCE-READINESS-CERT — Certifies the unauthenticated auth-persistence readiness contract, its fail-closed 503 state, its ready-only bounded response, and login's 503 translation for Mongo persistence outages.
  v1.3.0-R10C2F8A1-AUTH-ROUTER-AUTHORITATIVE-MFA-CERT-METADATA-REPAIR —
  Preserves the F8A PRE_AUTH fixture reconciliation unchanged and repairs
  only its accidentally regressed certificate version lineage and metadata;
  no test or production semantics changed.
  v1.1.0-R10C2F8A-AUTH-ROUTER-AUTHORITATIVE-MFA-CERT-RECONCILIATION —
  Reconciles the deterministic registry fixture with the explicit PRE_AUTH
  issuer while retaining generic compatibility and all authority assertions.
  v1.2.1-PYRIGHT-CLOSURE-CERT — Aligns the deterministic registry double's
  reread return annotation with its fail-closed inactive state.
  v1.1.0-AUTHORITATIVE-MFA-ROUTING-CERT — Added next-login reconciliation
  convergence and invalid-OTP fail-closed session assertions.
  v1.0.0-AUTHORITATIVE-MFA-ROUTING-CERT — Initial focused certificate.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: No real credentials, OTP secrets, tokens, or MongoDB.
TENANT BOUNDARY: Discovery returns only the exact registry match.
AUTHORITY BOUNDARY: HTTP-state translation only; AuthRegistry owns durable auth.
FINANCIAL AUTHORITY BOUNDARY: None; Kennel EOS remains exclusive.
"""

from __future__ import annotations

import asyncio
from types import SimpleNamespace
from typing import Any, cast

import pytest
from fastapi import HTTPException, Request
from pymongo.errors import ConnectionFailure

from tools.eos.api import auth_router
from tools.eos.saas.domain.auth import AuthRequest, DiscoverRequest, VerifyOTPRequest


def _user(*, enrolled: bool, user_id: str = "WILSYAUTH-test") -> SimpleNamespace:
    return SimpleNamespace(
        id=user_id,
        email="person@example.com",
        firstName="Test",
        lastName="Person",
        role="FIELD_DEPUTY",
        permissions=["legal:read"],
        tenantId="TENANT-TEST",
        mfaRegistered=enrolled,
        hasSignedCovenant=True,
    )


class _Registry:
    def __init__(self, user: SimpleNamespace, secret: str | None = None) -> None:
        self.user = user
        self.secret = secret
        self.get_uri_calls = 0
        self.update_calls = 0
        self.reread_calls = 0
        self.session_calls = 0
        self.generic_issuer_calls: list[tuple[Any, ...]] = []
        self.pre_auth_issuer_calls: list[tuple[str, str, str, list[str]]] = []
        self.access_issuer_calls: list[tuple[Any, ...]] = []
        self.persisted = user.mfaRegistered

    def authenticate(self, _email: str, _password: str) -> SimpleNamespace:
        return self.user

    def get_otp_secret(self, _user_id: str) -> str | None:
        return self.secret

    def get_otp_uri(self, _user_id: str, _email: str) -> str:
        self.get_uri_calls += 1
        return "otpauth://totp/Wilsy%20OS"

    def generate_jwt(self, *_args: Any) -> str:
        self.generic_issuer_calls.append(_args)
        return "temporary-token"

    def generate_pre_auth_jwt(
        self,
        user_id: str,
        tenant_id: str,
        role: str,
        permissions: list[str],
    ) -> str:
        self.pre_auth_issuer_calls.append(
            (user_id, tenant_id, role, list(permissions))
        )
        return "temporary-token"

    def generate_access_jwt(self, *_args: Any, **_kwargs: Any) -> str:
        self.access_issuer_calls.append(_args)
        raise AssertionError("MFA challenge must not use ACCESS issuance")

    def verify_otp(self, _user_id: str, _code: str) -> bool:
        return True

    def update_user(self, _user_id: str, **kwargs: Any) -> SimpleNamespace | None:
        self.update_calls += 1
        self.persisted = bool(kwargs["mfaRegistered"])
        self.user.mfaRegistered = self.persisted
        return self.user

    def get_user_by_email(self, _email: str) -> SimpleNamespace:
        return self.user

    def get_user_by_id(self, _user_id: str) -> SimpleNamespace | None:
        self.reread_calls += 1
        return self.user if self.persisted else None

    def create_session(self, _user: SimpleNamespace) -> SimpleNamespace:
        self.session_calls += 1
        return SimpleNamespace(token="session-token")



class _AllowedRateLimit:
    """Isolate MFA route behavior from the separately owned Mongo rate-limit store."""

    def require_allowed(self, **_kwargs: Any) -> None:
        return None

    def record_success(self, **_kwargs: Any) -> None:
        return None

    def record_failure(self, **_kwargs: Any) -> None:
        return None


def _allow_rate_limit(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(auth_router, "PrincipalAuthenticationRateLimit", _AllowedRateLimit)


def _run(coro: Any) -> Any:
    return asyncio.run(coro)


def _readiness_request(host: str = "127.0.0.1") -> Request:
    return cast(Request, SimpleNamespace(client=SimpleNamespace(host=host)))


def test_auth_persistence_readiness_is_hidden_from_remote_callers() -> None:
    with pytest.raises(HTTPException) as error:
        _run(auth_router.auth_persistence_readiness(_readiness_request("203.0.113.10")))

    assert error.value.status_code == 404
    assert error.value.detail == "NOT_FOUND"


def test_auth_persistence_readiness_fails_closed_without_database(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(auth_router, "is_db_ready", lambda: False)

    with pytest.raises(HTTPException) as error:
        _run(auth_router.auth_persistence_readiness(_readiness_request()))

    assert error.value.status_code == 503
    assert error.value.detail == "AUTH_PERSISTENCE_NOT_READY"


def test_auth_persistence_readiness_returns_bounded_ready_projection(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class _Collection:
        @staticmethod
        def find_one(query: dict[str, Any], projection: dict[str, int]) -> None:
            assert query == {"_id": {"$in": []}}
            assert projection == {"_id": 1}
            return None

    class _Database:
        @staticmethod
        def __getitem__(name: str) -> _Collection:
            assert name in {"users", "otp_secrets", "tenants"}
            return _Collection()

    monkeypatch.setattr(auth_router, "is_db_ready", lambda: True)
    monkeypatch.setattr(auth_router, "get_database", lambda: _Database())

    response = _run(auth_router.auth_persistence_readiness(_readiness_request()))

    assert response == {"status": "READY", "component": "AUTH_PERSISTENCE"}
    assert "database" not in repr(response).lower()
    assert "tenant" not in repr(response).lower()


def test_auth_persistence_readiness_fails_closed_when_login_collection_read_is_denied(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class _Collection:
        @staticmethod
        def find_one(_query: dict[str, Any], _projection: dict[str, int]) -> None:
            raise ConnectionFailure("AUTH_COLLECTION_READ_DENIED")

    class _Database:
        @staticmethod
        def __getitem__(_name: str) -> _Collection:
            return _Collection()

    monkeypatch.setattr(auth_router, "is_db_ready", lambda: True)
    monkeypatch.setattr(auth_router, "get_database", lambda: _Database())

    with pytest.raises(HTTPException) as error:
        _run(auth_router.auth_persistence_readiness(_readiness_request()))

    assert error.value.status_code == 503
    assert error.value.detail == "AUTH_PERSISTENCE_NOT_READY"


def test_auth_persistence_readiness_fails_closed_when_database_handle_is_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(auth_router, "is_db_ready", lambda: True)
    monkeypatch.setattr(auth_router, "get_database", lambda: None)

    with pytest.raises(HTTPException) as error:
        _run(auth_router.auth_persistence_readiness(_readiness_request()))

    assert error.value.status_code == 503
    assert error.value.detail == "AUTH_PERSISTENCE_NOT_READY"


def test_login_maps_mongo_persistence_outage_to_service_unavailable(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class _UnavailableRegistry:
        @staticmethod
        def authenticate(_email: str, _password: str) -> None:
            raise ConnectionFailure("AUTH_DATABASE_UNAVAILABLE")

    _allow_rate_limit(monkeypatch)
    monkeypatch.setattr(
        auth_router, "get_auth_registry", lambda _tenant: _UnavailableRegistry()
    )

    with pytest.raises(HTTPException) as error:
        _run(auth_router.login(AuthRequest(email="person@example.com", password="valid", tenant_id="TENANT-TEST"), _readiness_request()))

    assert error.value.status_code == 503
    assert error.value.detail == "Database error during login. Please try again later."


@pytest.mark.parametrize(
    ("enrolled", "secret", "expected_status", "qr_expected"),
    [
        (True, "SECRET", "MFA_REQUIRED", False),
        (False, "SECRET", "MFA_RECONCILIATION_REQUIRED", False),
        (False, None, "MFA_SETUP", True),
    ],
)
def test_login_exposes_exact_authoritative_mfa_state(
    monkeypatch: pytest.MonkeyPatch,
    enrolled: bool,
    secret: str | None,
    expected_status: str,
    qr_expected: bool,
) -> None:
    registry = _Registry(_user(enrolled=enrolled), secret)
    _allow_rate_limit(monkeypatch)
    monkeypatch.setattr(auth_router, "get_auth_registry", lambda _tenant: registry)

    response = _run(auth_router.login(AuthRequest(email="person@example.com", password="valid", tenant_id="TENANT-TEST"), _readiness_request()))

    assert response.status == expected_status
    assert bool(response.qrCode) is qr_expected
    if not qr_expected:
        assert registry.get_uri_calls == 0
    assert response.refreshToken is None
    assert response.tempToken == "temporary-token"
    assert registry.pre_auth_issuer_calls == [
        ("WILSYAUTH-test", "TENANT-TEST", "FIELD_DEPUTY", ["legal:read"])
    ]
    assert registry.generic_issuer_calls == []
    assert registry.access_issuer_calls == []
    assert registry.session_calls == 0



def _http_state_factor_session_adapter(
    registry: Any,
    user: Any,
) -> Any:
    """Test-only seam for separately certified factor-currentness composition."""
    return registry.create_session(user)


def test_legacy_otp_verification_persists_and_rereads_before_session(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    registry = _Registry(_user(enrolled=False), "SECRET")
    _allow_rate_limit(monkeypatch)
    monkeypatch.setattr(
        auth_router,
        "_create_factor_current_session",
        _http_state_factor_session_adapter,
    )
    events: list[str] = []
    original_update = registry.update_user
    original_reread = registry.get_user_by_id
    original_session = registry.create_session

    def update(*args: Any, **kwargs: Any) -> Any:
        events.append("update")
        return original_update(*args, **kwargs)

    def reread(*args: Any, **kwargs: Any) -> Any:
        events.append("reread")
        return original_reread(*args, **kwargs)

    def session(*args: Any, **kwargs: Any) -> Any:
        events.append("session")
        return original_session(*args, **kwargs)

    registry.update_user = update  # type: ignore[method-assign]
    registry.get_user_by_id = reread  # type: ignore[method-assign]
    registry.create_session = session  # type: ignore[method-assign]
    monkeypatch.setattr(auth_router, "get_auth_registry", lambda _tenant: registry)

    response = _run(auth_router.verify_otp(VerifyOTPRequest(email="person@example.com", code="123456", tenant_id="TENANT-TEST")))

    assert response.status == "AUTHENTICATED"
    assert events == ["update", "reread", "session"]
    assert registry.session_calls == 1


def test_reconciled_user_returns_normal_mfa_challenge_on_next_login(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    registry = _Registry(_user(enrolled=False), "SECRET")
    monkeypatch.setattr(
        auth_router,
        "_create_factor_current_session",
        _http_state_factor_session_adapter,
    )
    _allow_rate_limit(monkeypatch)
    monkeypatch.setattr(auth_router, "get_auth_registry", lambda _tenant: registry)

    _run(auth_router.verify_otp(VerifyOTPRequest(email="person@example.com", code="123456", tenant_id="TENANT-TEST")))
    response = _run(auth_router.login(AuthRequest(email="person@example.com", password="valid", tenant_id="TENANT-TEST"), _readiness_request()))

    assert response.status == "MFA_REQUIRED"
    assert response.qrCode is None
    assert registry.get_uri_calls == 0
    assert registry.pre_auth_issuer_calls == [
        ("WILSYAUTH-test", "TENANT-TEST", "FIELD_DEPUTY", ["legal:read"])
    ]
    assert registry.generic_issuer_calls == []
    assert registry.access_issuer_calls == []


def test_invalid_otp_fails_closed_without_session(monkeypatch: pytest.MonkeyPatch) -> None:
    registry = _Registry(_user(enrolled=True), "SECRET")
    _allow_rate_limit(monkeypatch)
    registry.verify_otp = lambda *_args: False  # type: ignore[method-assign]
    monkeypatch.setattr(auth_router, "get_auth_registry", lambda _tenant: registry)

    with pytest.raises(HTTPException) as error:
        _run(auth_router.verify_otp(VerifyOTPRequest(email="person@example.com", code="123456", tenant_id="TENANT-TEST")))

    assert error.value.status_code == 401
    assert registry.session_calls == 0


def test_setup_persistence_failure_never_creates_session(monkeypatch: pytest.MonkeyPatch) -> None:
    registry = _Registry(_user(enrolled=False), None)
    _allow_rate_limit(monkeypatch)
    registry.secret = "SECRET"
    registry.update_user = lambda *_args, **_kwargs: None  # type: ignore[method-assign]
    monkeypatch.setattr(auth_router, "get_auth_registry", lambda _tenant: registry)

    with pytest.raises(HTTPException) as error:
        _run(auth_router.validate_mfa_setup(VerifyOTPRequest(email="person@example.com", code="123456", tenant_id="TENANT-TEST")))

    assert error.value.status_code == 500
    assert registry.session_calls == 0


def test_discovery_has_no_unknown_alias_fallback(monkeypatch: pytest.MonkeyPatch) -> None:
    class _TenantRegistry:
        @staticmethod
        def get_tenant_by_alias(_alias: str) -> None:
            return None

    monkeypatch.setattr(auth_router, "TenantRegistry", _TenantRegistry)
    with pytest.raises(HTTPException) as error:
        _run(auth_router.discover(DiscoverRequest(alias="unknown-workspace")))
    assert error.value.status_code == 404


def test_discovery_canonical_not_found_is_bounded_404(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class _TenantRegistry:
        @staticmethod
        def resolve_canonical_tenant(
            _reference: str,
            *,
            allow_alias: bool = False,
        ) -> None:
            assert allow_alias is True
            raise auth_router.TenantRegistryError(
                "TENANT_REGISTRY_CANONICAL_NOT_FOUND"
            )

    monkeypatch.setattr(auth_router, "TenantRegistry", _TenantRegistry)

    with pytest.raises(HTTPException) as error:
        _run(
            auth_router.discover(
                DiscoverRequest(alias="unknown-workspace")
            )
        )

    assert error.value.status_code == 404
    assert error.value.detail == "Tenant not found"


def test_discovery_canonical_registry_fault_remains_500(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class _TenantRegistry:
        @staticmethod
        def resolve_canonical_tenant(
            _reference: str,
            *,
            allow_alias: bool = False,
        ) -> None:
            assert allow_alias is True
            raise auth_router.TenantRegistryError(
                "TENANT_REGISTRY_CANONICAL_CORRUPT"
            )

    monkeypatch.setattr(auth_router, "TenantRegistry", _TenantRegistry)

    with pytest.raises(HTTPException) as error:
        _run(
            auth_router.discover(
                DiscoverRequest(alias="corrupt-workspace")
            )
        )

    assert error.value.status_code == 500


def test_discovery_projects_only_server_issued_tenant_identity_fields(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    organization = SimpleNamespace(
        organization_name="Acme Display",
        legal_name="Acme Legal Holdings (Pty) Ltd",
        regions=["Africa"],
        plan=SimpleNamespace(value="ENTERPRISE"),
    )
    tenant = SimpleNamespace(
        tenant_id="TENANT-ACME",
        alias="acme",
        organization=organization,
        status="ACTIVE",
        verified=True,
    )

    class _TenantRegistry:
        @staticmethod
        def get_tenant_by_alias(_alias: str) -> SimpleNamespace:
            return tenant

    monkeypatch.setattr(auth_router, "TenantRegistry", _TenantRegistry)
    response = _run(auth_router.discover(DiscoverRequest(alias="acme")))

    assert response["tenant"] == {
        "tenantId": "TENANT-ACME",
        "alias": "acme",
        "name": "Acme Display",
        "region": "Africa",
        "plan": "ENTERPRISE",
        "status": "ACTIVE",
        "legalName": "Acme Legal Holdings (Pty) Ltd",
        "verified": True,
    }


def test_discovery_does_not_infer_missing_legal_name_or_verification(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    organization = SimpleNamespace(
        organization_name="Display Only",
        legal_name=None,
        regions=[],
        plan=SimpleNamespace(value="COMMUNITY"),
    )
    tenant = SimpleNamespace(
        tenant_id="TENANT-DISPLAY",
        alias="display",
        organization=organization,
        status="ACTIVE",
    )

    class _TenantRegistry:
        @staticmethod
        def get_tenant_by_alias(_alias: str) -> SimpleNamespace:
            return tenant

    monkeypatch.setattr(auth_router, "TenantRegistry", _TenantRegistry)
    response = _run(auth_router.discover(DiscoverRequest(alias="display")))

    assert "legalName" not in response["tenant"]
    assert "verified" not in response["tenant"]


def test_direct_terminal_or_financial_authority_is_not_exposed() -> None:
    source = auth_router.__file__
    assert source is not None
    text = open(source, encoding="utf-8").read()
    assert "ServiceExecution" not in text
    assert "ReturnOfService" not in text
    assert "refreshToken=" not in text


"""
ARTIFACT: tests/unit/test_auth_router_authoritative_mfa.py
VERSION: v1.6.5-EXPLICIT-DISCOVERED-TENANT-BOUNDARY
AUTHORITY BOUNDARY: deterministic HTTP-state certificate only
TENANT POSTURE: unknown aliases fail closed without directory enumeration
FAIL-CLOSED POSTURE: persistence uncertainty cannot issue a session
FINANCIAL EXECUTION AUTHORITY: none; Kennel EOS remains exclusive
END OF WILSY OS SOVEREIGN ARTIFACT
"""
