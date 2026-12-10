"""TITLE: WILSY Isolated HR Practice Session Renewal Worker
VERSION: v1.0.0-CHILD-DATABASE-SESSION-ROTATION
AUTHORITY: Canonical Founder Owner reauthentication via the local durable bridge.
EPITOME: Rotate only an existing synthetic HR actor's session in the exact
         disposable child EOS Mongo database and signing environment.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/engineering/hr_practice_session_renewal.py
CERTIFICATION / UPDATE DATE: 2026-12-11.
COLLABORATION / OWNERSHIP: HQ durable practice bridge and isolated child EOS runtime.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Local-only subprocess, owner-only descriptor, test-only Mongo, no cloud credentials.
TENANT BOUNDARY: Exact browser-tenant UUID and one existing HR Manager or HR Director principal.
AUTHORITY BOUNDARY: No principal, tenant, role, membership or employment authority is created.
FINANCIAL AUTHORITY BOUNDARY: None.
CHANGELOG: v1.0.0-CHILD-DATABASE-SESSION-ROTATION uses the child EOS environment and JWT signing secret so the new bearer is verifiable by the existing practice process.
"""
from __future__ import annotations

import json
import os
import re
import stat
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit


class RenewalDenied(RuntimeError):
    """Safe, non-secret renewal failure code."""


def _load_descriptor(role: str, principal_id: str, tenant_id: str, descriptor_path: str) -> dict[str, Any]:
    env = os.environ
    if (env.get("ENV") not in {"development", "test"} or env.get("WILSY_ENV") != "test"
            or env.get("WILSY_ENGINEERING_TEST_MODE") != "isolated"
            or env.get("WILSY_ENGINEERING_MANAGED_HR") != "1"):
        raise RenewalDenied("HR_PRACTICE_TEST_MODE_REQUIRED")
    if env.get("WILSY_ENGINEERING_HR_PRACTICE_STATE_FILE") != descriptor_path:
        raise RenewalDenied("HR_PRACTICE_DESCRIPTOR_BINDING_INVALID")
    revision = env.get("WILSY_ENGINEERING_SOURCE_REVISION", "")
    if not re.fullmatch(r"[a-f0-9]{40}", revision):
        raise RenewalDenied("HR_PRACTICE_SOURCE_REVISION_INVALID")
    if not env.get("WILSY_JWT_SECRET"):
        raise RenewalDenied("HR_PRACTICE_SIGNING_AUTHORITY_UNAVAILABLE")
    if (env.get("AWS_EC2_METADATA_DISABLED", "").lower() != "true"
            or env.get("AWS_SHARED_CREDENTIALS_FILE") != os.devnull
            or env.get("AWS_CONFIG_FILE") != os.devnull
            or any(env.get(key) for key in (
                "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN",
                "AWS_PROFILE", "AWS_WEB_IDENTITY_TOKEN_FILE", "AWS_ROLE_ARN",
                "AWS_CONTAINER_CREDENTIALS_RELATIVE_URI", "AWS_CONTAINER_CREDENTIALS_FULL_URI",
            ))):
        raise RenewalDenied("HR_PRACTICE_CLOUD_CREDENTIALS_FORBIDDEN")
    mongo = urlsplit(env.get("MONGODB_URI", ""))
    if (mongo.scheme != "mongodb" or mongo.hostname != "127.0.0.1"
            or not mongo.port or not 1024 <= mongo.port <= 65535
            or not re.fullmatch(r"/wilsy_l8_8m_r3_engineering_[a-f0-9]{20}", mongo.path)
            or mongo.username or mongo.password):
        raise RenewalDenied("HR_PRACTICE_DATABASE_SCOPE_INVALID")
    if role not in {"hr_manager", "hr_director"}:
        raise RenewalDenied("HR_PRACTICE_ROLE_INVALID")
    if not re.fullmatch(r"browser-tenant-[a-f0-9]{32}", tenant_id):
        raise RenewalDenied("HR_PRACTICE_TENANT_INVALID")
    if not principal_id or len(principal_id) > 128:
        raise RenewalDenied("HR_PRACTICE_PRINCIPAL_INVALID")

    path = Path(descriptor_path)
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "rb") as stream:
            info = os.fstat(stream.fileno())
            if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid()
                    or stat.S_IMODE(info.st_mode) != 0o600 or info.st_size > 8192):
                raise RenewalDenied("HR_PRACTICE_DESCRIPTOR_CUSTODY_INVALID")
            data = json.load(stream)
    except RenewalDenied:
        raise
    except (OSError, ValueError, TypeError):
        raise RenewalDenied("HR_PRACTICE_DESCRIPTOR_UNAVAILABLE") from None

    if not isinstance(data, dict):
        raise RenewalDenied("HR_PRACTICE_DESCRIPTOR_UNAVAILABLE")
    actors = data.get("actors")
    actor = actors.get(role) if isinstance(actors, dict) else None
    screening = data.get("screening_entry")
    origin = data.get("origin", "")
    if (data.get("schema") != "WILSY-ENGINEERING-ISOLATED-HR-PRACTICE/V1"
            or data.get("scope") != "DISPOSABLE_HR_BUSINESS_ONLY"
            or data.get("production_certified") is not False
            or data.get("protected_identity_route_verified") is not True
            or data.get("source_revision") != revision
            or data.get("tenant_id") != tenant_id
            or not re.fullmatch(r"http://127\.0\.0\.1:[1-9]\d{3,4}", str(origin))
            or not isinstance(actor, dict)
            or actor.get("principal_id") != principal_id
            or not isinstance(actor.get("access_token"), str)
            or len(actor["access_token"]) < 50
            or not isinstance(actors, dict)
            or set(actors) != {"hr_manager", "hr_director"}
            or actors["hr_manager"].get("principal_id") == actors["hr_director"].get("principal_id")
            or not isinstance(screening, dict)
            or not re.fullmatch(r"CND-[A-F0-9]{32}", str(screening.get("candidate_id", "")))
            or not re.fullmatch(r"REQ-[A-F0-9]{24}", str(screening.get("requisition_id", "")))
            or screening.get("stage") != "SCREENING" or screening.get("revision") != 2
            or screening.get("application_evidence_verified") is not True
            or screening.get("protected_identity_verified") is not True
            or screening.get("screening_decision_recorded") is not False):
        raise RenewalDenied("HR_PRACTICE_DESCRIPTOR_AUTHORITY_MISMATCH")
    return data


def renew_session(
    role: str,
    tenant_id: str,
    principal_id: str,
    descriptor_path: str,
    *,
    registry: Any = None,
    mongo_client: Any = None,
) -> str:
    """Rotate only the existing synthetic actor's sessions in its own Mongo."""
    _load_descriptor(role, principal_id, tenant_id, descriptor_path)
    from tools.eos.kernel import db as kernel_db
    from tools.eos.saas.auth.auth_registry import get_auth_registry

    client = mongo_client or kernel_db.get_client()
    if client is None:
        raise RenewalDenied("HR_PRACTICE_DATABASE_UNAVAILABLE")
    authority = registry or get_auth_registry(None)
    session = client.start_session()
    try:
        session.start_transaction()
        user = authority.get_user_by_id(principal_id, session=session)
        expected_role = "HR_MANAGER" if role == "hr_manager" else "HR_DIRECTOR"
        if (user is None or user.tenantId != tenant_id
                or str(user.role).upper() != expected_role
                or getattr(user, "mfaRegistered", False) is not True):
            raise RenewalDenied("HR_PRACTICE_ACTOR_AUTHORITY_DENIED")
        authority.revoke_sessions(tenant_id, principal_id, session=session)
        authority.revoke_refresh_tokens(tenant_id, principal_id, session=session)
        created = authority.create_session(user, session=session)
        token = getattr(created, "token", None)
        if not isinstance(token, str) or len(token) < 50:
            raise RenewalDenied("HR_PRACTICE_SESSION_ISSUANCE_INVALID")
        session.commit_transaction()
        return token
    except RenewalDenied:
        if bool(getattr(session, "in_transaction", False)):
            session.abort_transaction()
        raise
    except Exception:
        if bool(getattr(session, "in_transaction", False)):
            session.abort_transaction()
        raise RenewalDenied("HR_PRACTICE_SESSION_RENEWAL_FAILED") from None
    finally:
        session.end_session()


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 4:
        return 2
    role, tenant_id, principal_id, descriptor_path = args
    try:
        token = renew_session(role, tenant_id, principal_id, descriptor_path)
        print(json.dumps({
            "role": role, "tenant_id": tenant_id,
            "principal_id": principal_id, "token": token,
        }, separators=(",", ":")))
        return 0
    except RenewalDenied as error:
        print(str(error), file=sys.stderr)
        return 3
    except Exception:
        print("HR_PRACTICE_SESSION_RENEWAL_FAILED", file=sys.stderr)
        return 4


if __name__ == "__main__":
    raise SystemExit(main())

# ARTIFACT: tools/eos/engineering/hr_practice_session_renewal.py
# VERSION: v1.0.0-CHILD-DATABASE-SESSION-ROTATION
# AUTHORITY BOUNDARY: Exact synthetic actor session rotation only.
# TENANT POSTURE: Existing disposable browser tenant and actor only.
# FAIL-CLOSED POSTURE: No production Mongo, cloud credentials or role grants.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
