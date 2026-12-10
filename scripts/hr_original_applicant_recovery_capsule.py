"""
TITLE: WILSY Original Synthetic Applicant Recovery Capsule
VERSION: v1.0.4-REDACTED-REPLAY-DIAGNOSTICS
AUTHORITY: Explicit local operator of the existing disposable HR company only.
EPITOME: Preserve operator-supplied original applicant fields only after the
         original EOS verifies exact encrypted-profile replay; never extract a key.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/hr_original_applicant_recovery_capsule.py
COLLABORATION / OWNERSHIP: Original managed HR EOS, protected applicant registry, encrypted recovery custody.
CERTIFICATION / UPDATE DATE: 2026-12-09
CHANGELOG: v1.0.4-REDACTED-REPLAY-DIAGNOSTICS retains direct process and exact database provenance, validates original field syntax locally, classifies EOS denial using only allowlisted error codes, and defers passphrase input until exact replay succeeds.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No PII, tokens, key bytes, response bodies or raw exceptions printed; no process memory inspection; no plaintext file.
TENANT BOUNDARY: Exact existing disposable local HR tenant, database, process and candidate; never production.
AUTHORITY BOUNDARY: Original EOS authenticated profile replay remains authoritative; no new permission, profile binding or employment.
FINANCIAL AUTHORITY BOUNDARY: None.
TRANSACTION BOUNDARY: Only original idempotent profile replay via EOS; read-only Mongo snapshot comparisons; local encrypted capsule only.
FAIL-CLOSED POSTURE: Missing immutable event, mismatched source, actor, payload or changed record stops without a capsule.
"""
from __future__ import annotations

import getpass
import hashlib
import hmac
import json
import os
from pathlib import Path
import re
import secrets
import stat
import sys
import tempfile
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit, parse_qsl
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
from pymongo import MongoClient
from pymongo.read_concern import ReadConcern

TENANT = "browser-tenant-4a0dd5530e8f485594164053e534c0df"
DATABASE = "wilsy_l8_8m_r3_engineering_c46322e9ce964db7829a"
CANDIDATE = "CND-7AA9E1CDE8964C1798D06A53E7F716D1"
PID = 3371
BROWSER_ORIGIN = "http://127.0.0.1:65436"
MONGO = (
    "mongodb://127.0.0.1:65418/" + DATABASE
    + "?replicaSet=wilsyVendorCertRS&directConnection=true"
)
MAGIC = b"WILSY-HR-ORIGINAL-RECOVERY/V1\x00"
CANDIDATE_FIELDS = (
    "tenant_id", "candidate_id", "requisition_id", "candidate_profile_reference",
    "stage", "revision",
)


class RecoveryDenied(RuntimeError):
    """Stable local denial code; does not expose protected data."""


def deny(code: str) -> None:
    """Abort recovery without changing original custody."""
    raise RecoveryDenied(code)


class NoRedirect(HTTPRedirectHandler):
    """Never forward original HR credentials to another origin."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        """Refuse all redirection, including localhost aliases."""
        return None


def read_private_descriptor(path: Path) -> dict:
    """Read only the original owner-only descriptor, never display its contents."""
    if (path.parent.resolve() != Path(tempfile.gettempdir()).resolve()
            or not path.name.startswith("wilsy-hr-practice-")
            or path.suffix != ".json"):
        deny("ORIGINAL_DESCRIPTOR_SCOPE_DENIED")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(stream.fileno())
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid()
                or stat.S_IMODE(info.st_mode) != 0o600 or info.st_size > 65536):
            deny("ORIGINAL_DESCRIPTOR_CUSTODY_DENIED")
        data = json.load(stream)
    if (data.get("schema") != "WILSY-ENGINEERING-ISOLATED-HR-PRACTICE/V1"
            or data.get("scope") != "DISPOSABLE_HR_BUSINESS_ONLY"
            or data.get("tenant_id") != TENANT
            or data.get("production_certified") is not False):
        deny("ORIGINAL_DESCRIPTOR_SCOPE_DENIED")
    return data


def verified_eos_origin(args: list[str]) -> str:
    """Derive the direct loopback EOS endpoint from its owned process arguments."""
    if ("tools.eos.api.server:app" not in args or "uvicorn" not in args
            or args.count("--host") != 1 or args.count("--port") != 1):
        deny("ORIGINAL_EOS_COMMAND_UNVERIFIED")
    try:
        host = args[args.index("--host") + 1]
        raw_port = args[args.index("--port") + 1]
        port = int(raw_port)
    except (IndexError, ValueError):
        deny("ORIGINAL_EOS_COMMAND_UNVERIFIED")
    if host != "127.0.0.1" or not 1024 <= port <= 65535 or str(port) != raw_port:
        deny("ORIGINAL_EOS_LOOPBACK_BIND_DENIED")
    return "http://127.0.0.1:" + str(port)


def verify_original_environment(env: dict[str, str]) -> None:
    """Require exact managed synthetic scope; compare URI options structurally."""
    expected = {
        "WILSY_ENGINEERING_MANAGED_HR": "1",
        "WILSY_ENGINEERING_TEST_MODE": "isolated",
        "WILSY_HR_APPLICANT_KMS_PROVIDER": "ISOLATED_AESGCM",
        "WILSY_ENV": "test", "ENV": "development",
        "AWS_EC2_METADATA_DISABLED": "true",
        "AWS_SHARED_CREDENTIALS_FILE": os.devnull,
        "AWS_CONFIG_FILE": os.devnull,
    }
    for name, value in expected.items():
        if env.get(name) != value:
            deny("ORIGINAL_ENV_GUARD_FAILED_" + name)
    if env.get("WILSY_HR_APPLICANT_KEY_FILE"):
        deny("ORIGINAL_LEGACY_KEY_MODE_CHANGED")
    try:
        parsed = urlsplit(env.get("MONGODB_URI", ""))
        options = parse_qsl(parsed.query, keep_blank_values=True, strict_parsing=True)
        if (parsed.scheme != "mongodb" or parsed.netloc != "127.0.0.1:65418"
                or parsed.path != "/" + DATABASE or parsed.fragment
                or sorted(options) != sorted([("replicaSet", "wilsyVendorCertRS"),
                                               ("directConnection", "true")])):
            deny("ORIGINAL_MONGO_SCOPE_DENIED")
    except ValueError:
        deny("ORIGINAL_MONGO_SCOPE_DENIED")


def original_session() -> tuple[float, str, str, str]:
    """Verify original owned process and matching private browser descriptor."""
    import psutil
    proc = psutil.Process(PID)
    if not proc.is_running() or proc.uids().real != os.getuid():
        deny("ORIGINAL_PROCESS_UNAVAILABLE")
    direct_origin = verified_eos_origin(proc.cmdline())
    env = proc.environ()
    verify_original_environment(env)
    descriptor = read_private_descriptor(Path(env.get("WILSY_ENGINEERING_HR_PRACTICE_STATE_FILE", "")))
    if descriptor.get("origin") != BROWSER_ORIGIN:
        deny("ORIGINAL_BROWSER_ORIGIN_MISMATCH")
    actor = descriptor.get("actors", {}).get("hr_manager", {})
    token = actor.get("access_token")
    principal = actor.get("principal_id")
    if (not isinstance(token, str) or len(token) < 50
            or not isinstance(principal, str) or not principal):
        deny("ORIGINAL_HR_MANAGER_SESSION_UNAVAILABLE")
    return proc.create_time(), token, direct_origin, principal


SAFE_EOS_ERRORS = frozenset({
    "APPLICANT_PROFILE_DIVERGENT_REPLAY",
    "APPLICANT_PROFILE_DECRYPTION_UNAVAILABLE",
    "APPLICANT_PROFILE_EVENT_INCONSISTENT",
    "APPLICANT_PROFILE_FIELDS_INVALID",
    "APPLICANT_PROFILE_EMAIL_INVALID",
    "APPLICANT_PROFILE_PHONE_E164_REQUIRED",
    "APPLICANT_PROFILE_TOO_LARGE",
    "APPLICANT_PROFILE_INDEX_UNAVAILABLE",
    "APPLICANT_PROFILE_WRITE_UNAVAILABLE",
    "APPLICANT_PROFILE_READ_UNAVAILABLE",
    "APPLICANT_PROFILE_PAYLOAD_CORRUPT",
    "APPLICANT_PROFILE_SCHEMA_INVALID",
    "APPLICANT_PROFILE_CIPHERTEXT_INVALID",
    "APPLICANT_PROFILE_DEPENDENCY_UNAVAILABLE",
    "APPLICANT_PROFILE_KMS_CONFIGURATION_REQUIRED",
    "APPLICANT_PROFILE_CONCURRENT_CREATE",
    "APPLICANT_ISOLATED_ENCRYPTION_CONTEXT_DENIED",
    "HIRING_APPROVED_REQUISITION_REQUIRED",
    "HIRING_DATABASE_UNAVAILABLE",
    "FORBIDDEN",
    "UNAUTHORIZED",
    "VALIDATION_ERROR",
    "REQUEST_VALIDATION_ERROR",
    "INTERNAL_SERVER_ERROR",
})


def safe_eos_error(raw: bytes) -> dict:
    """Project only known institutional error codes, never PII or validation inputs."""
    if len(raw) > 32768:
        return {}
    try:
        value = json.loads(raw)
    except (ValueError, UnicodeError):
        return {}
    if not isinstance(value, dict):
        return {}
    for field in ("detail", "error_code", "code"):
        code = value.get(field)
        if isinstance(code, str) and code in SAFE_EOS_ERRORS:
            return {"safe_error": code}
    if isinstance(value.get("detail"), list):
        return {"safe_error": "REQUEST_VALIDATION_ERROR"}
    return {}


def validate_original_fields(fields: dict[str, str]) -> None:
    """Reject invalid syntax locally without changing any user-entered value."""
    if any(not value or value != value.strip() or len(value) > 240
           or any(ord(c) < 32 for c in value) for value in fields.values()):
        deny("RECOVERY_ORIGINAL_FIELDS_INVALID")
    email = fields["contact_email"]
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        deny("RECOVERY_ORIGINAL_EMAIL_INVALID")
    if "contact_phone" in fields and not re.fullmatch(r"\+[1-9]\d{1,14}", fields["contact_phone"]):
        deny("RECOVERY_ORIGINAL_PHONE_E164_REQUIRED")


def request_eos(origin: str, token: str, suffix: str, *, payload: dict | None = None,
                idempotency_key: str | None = None) -> tuple[int, dict]:
    """Invoke only the exact source candidate read or prior profile replay."""
    candidate_suffix = "/api/hr/hiring/candidates/" + CANDIDATE
    if suffix == candidate_suffix and payload is None and idempotency_key is None:
        method, body = "GET", None
    elif suffix == "/api/hr/hiring/profiles" and payload is not None and idempotency_key:
        method, body = "POST", json.dumps(payload, ensure_ascii=False).encode("utf-8")
    else:
        deny("ORIGINAL_ROUTE_DENIED")
    headers = {"Authorization": "Bearer " + token, "X-Tenant-ID": TENANT,
               "Accept": "application/json"}
    if body is not None:
        headers.update({"Content-Type": "application/json", "Idempotency-Key": idempotency_key})
    if not re.fullmatch(r"http://127\.0\.0\.1:[0-9]{4,5}", origin):
        deny("ORIGINAL_DIRECT_EOS_ORIGIN_DENIED")
    request = Request(origin + suffix, data=body, headers=headers, method=method)
    try:
        with build_opener(ProxyHandler({}), NoRedirect()).open(request, timeout=10) as response:
            raw = response.read(32769)
            if len(raw) > 32768:
                deny("ORIGINAL_RESPONSE_LIMIT_EXCEEDED")
            value = json.loads(raw)
            if not isinstance(value, dict):
                deny("ORIGINAL_RESPONSE_INVALID")
            return response.status, value
    except HTTPError as error:
        with error:
            return error.code, safe_eos_error(error.read(32769))
    except (URLError, OSError, ValueError):
        deny("ORIGINAL_EOS_READ_UNAVAILABLE")


def source_snapshot(client: MongoClient) -> tuple[dict, dict, dict]:
    """Read the exact candidate, profile and unique immutable creation event."""
    db = client[DATABASE]
    with client.start_session() as session:
        with session.start_transaction(read_concern=ReadConcern("snapshot")):
            candidate = db["wilsy_hr_candidate_applications"].find_one(
                {"tenant_id": TENANT, "candidate_id": CANDIDATE}, session=session)
            if not candidate or candidate.get("stage") != "SCREENING":
                deny("ORIGINAL_SCREENING_CANDIDATE_UNVERIFIED")
            reference = candidate.get("candidate_profile_reference")
            requisition = candidate.get("requisition_id")
            if not isinstance(reference, str) or not re.fullmatch(r"applicant-profile://[a-f0-9]{32}", reference):
                deny("ORIGINAL_PROFILE_REFERENCE_INVALID")
            if not isinstance(requisition, str) or not requisition:
                deny("ORIGINAL_REQUISITION_UNVERIFIED")
            profile = db["wilsy_hr_protected_applicant_profiles"].find_one(
                {"tenant_id": TENANT, "profile_reference": reference,
                 "requisition_id": requisition}, session=session)
            events = list(db["wilsy_hr_protected_applicant_profile_events"].find(
                {"tenant_id": TENANT, "profile_reference": reference,
                 "requisition_id": requisition, "action": "APPLICANT_PROFILE_CREATED"},
                session=session).limit(2))
            if not profile or len(events) != 1:
                deny("ORIGINAL_IMMUTABLE_PROFILE_EVENT_REQUIRED")
            event = events[0]
            key = event.get("idempotency_key")
            blob = profile.get("ciphertext")
            if (not isinstance(key, str) or not 1 <= len(key) <= 160
                    or event.get("actor_principal_id") != profile.get("created_by_principal_id")
                    or not isinstance(blob, bytes)
                    or not blob.startswith(b"WILSY-HR-ISOLATED-V1:")
                    or profile.get("kms_key_id") != "WILSY-ISOLATED-HR-APPLICANT"):
                deny("ORIGINAL_PROFILE_CUSTODY_UNVERIFIED")
            return candidate, profile, event


def verify_candidate_read(candidate: dict, status: int, record: dict) -> None:
    """Require authenticated source equality, not a database-only inference."""
    if status != 200 or any(record.get(k) != candidate.get(k) for k in CANDIDATE_FIELDS):
        deny("ORIGINAL_AUTHENTICATED_CANDIDATE_READ_MISMATCH")


def verify_exact_replay(before: tuple[dict, dict, dict], after: tuple[dict, dict, dict],
                        status: int, record: dict) -> None:
    """Require the prior profile reference and unchanged original records."""
    if before != after:
        deny("ORIGINAL_SOURCE_CHANGED_DURING_RECOVERY")
    if status != 201:
        code = record.get("safe_error")
        suffix = code if isinstance(code, str) and code in SAFE_EOS_ERRORS else "UNCLASSIFIED"
        deny("ORIGINAL_PROFILE_REPLAY_NOT_VERIFIED_HTTP_" + str(status) + "_" + suffix)
    if record.get("custody_state") != "ENCRYPTED" or (
            record.get("profile_reference") != before[0].get("candidate_profile_reference")):
        deny("ORIGINAL_PROFILE_REPLAY_NOT_VERIFIED_RESPONSE_MISMATCH")


def capsule_key(passphrase: str, salt: bytes) -> bytes:
    """Derive a recovery-only key; unrelated to the original or future EOS key."""
    if not isinstance(passphrase, str) or len(passphrase) < 12:
        deny("RECOVERY_PASSPHRASE_TOO_SHORT")
    return Scrypt(salt=salt, length=32, n=2**15, r=8, p=1).derive(passphrase.encode("utf-8"))


def seal_capsule(record: dict, passphrase: str) -> bytes:
    """Encrypt exact replay-verified fields and scope; immediately verify readback."""
    salt, nonce = secrets.token_bytes(16), secrets.token_bytes(12)
    plain = json.dumps(record, sort_keys=True, ensure_ascii=False,
                       separators=(",", ":")).encode("utf-8")
    aes = AESGCM(capsule_key(passphrase, salt))
    ciphertext = aes.encrypt(nonce, plain, MAGIC)
    if not hmac.compare_digest(aes.decrypt(nonce, ciphertext, MAGIC), plain):
        deny("RECOVERY_CAPSULE_READBACK_FAILED")
    return MAGIC + salt + nonce + ciphertext


def open_capsule(blob: bytes, passphrase: str) -> dict:
    """Verify and decode a private recovery capsule in memory only; no import or mutation."""
    if not blob.startswith(MAGIC) or len(blob) < len(MAGIC) + 16 + 12 + 16:
        deny("RECOVERY_CAPSULE_FORMAT_INVALID")
    start = len(MAGIC)
    salt = blob[start:start+16]
    nonce = blob[start+16:start+28]
    plain = AESGCM(capsule_key(passphrase, salt)).decrypt(nonce, blob[start+28:], MAGIC)
    record = json.loads(plain)
    if not isinstance(record, dict):
        deny("RECOVERY_CAPSULE_FORMAT_INVALID")
    return record


def write_capsule(directory: Path, blob: bytes) -> Path:
    """Create an owner-only encrypted file exclusively, without replacing any backup."""
    directory.mkdir(mode=0o700, exist_ok=True)
    info = directory.lstat()
    if (not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid()
            or stat.S_IMODE(info.st_mode) != 0o700 or directory.resolve() != directory):
        deny("RECOVERY_DIRECTORY_CUSTODY_DENIED")
    path = directory / ("original-screening-recovery-" + secrets.token_hex(8) + ".enc")
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "wb") as stream:
        stream.write(blob)
        stream.flush()
        os.fsync(stream.fileno())
    if not hmac.compare_digest(path.read_bytes(), blob):
        deny("RECOVERY_CAPSULE_FILE_READBACK_FAILED")
    return path


def main() -> None:
    """Execute an operator-confirmed, exact replay; retain original source unchanged."""
    if not sys.stdin.isatty():
        deny("INTERACTIVE_PRIVATE_INPUT_REQUIRED")
    session_proof = original_session()
    _, token, origin, principal = session_proof
    with MongoClient(MONGO, serverSelectionTimeoutMS=3000) as client:
        hello = client.admin.command("hello")
        if hello.get("setName") != "wilsyVendorCertRS" or hello.get("isWritablePrimary") is not True:
            deny("ORIGINAL_REPLICA_SET_UNVERIFIED")
        before = source_snapshot(client)
        candidate, profile, event = before
        if event.get("actor_principal_id") != principal:
            deny("ORIGINAL_PROFILE_CREATOR_SESSION_MISMATCH")
        verify_candidate_read(candidate, *request_eos(origin, token, "/api/hr/hiring/candidates/" + CANDIDATE))
        print("ORIGINAL_SCOPE_AND_PROFILE_EVENT_VERIFIED")
        print("Enter the EXACT original synthetic applicant fields; do not guess.")
        fields = {
            "legal_given_name": getpass.getpass("Original given name: "),
            "legal_family_name": getpass.getpass("Original family name: "),
            "contact_email": getpass.getpass("Original email: "),
        }
        phone = getpass.getpass("Original E.164 phone (empty only if omitted): ")
        if phone:
            fields["contact_phone"] = phone
        validate_original_fields(fields)
        if original_session() != session_proof or source_snapshot(client) != before:
            deny("ORIGINAL_SOURCE_CHANGED_BEFORE_REPLAY")
        status, result = request_eos(
            origin, token, "/api/hr/hiring/profiles",
            payload={"requisition_id": candidate["requisition_id"], **fields},
            idempotency_key=event["idempotency_key"],
        )
        after = source_snapshot(client)
        verify_exact_replay(before, after, status, result)
        verify_candidate_read(candidate, *request_eos(origin, token, "/api/hr/hiring/candidates/" + CANDIDATE))
        if original_session() != session_proof:
            deny("ORIGINAL_PROCESS_CHANGED_DURING_RECOVERY")
        print("ORIGINAL_PROFILE_EXACT_REPLAY_VERIFIED")
        print("ORIGINAL_CANDIDATE_AND_PROFILE_UNCHANGED")
        passphrase = getpass.getpass("New recovery capsule passphrase (12+ characters): ")
        if len(passphrase) < 12 or not hmac.compare_digest(
                passphrase.encode("utf-8"), getpass.getpass("Repeat recovery passphrase: ").encode("utf-8")):
            deny("RECOVERY_PASSPHRASE_DENIED")
        if original_session() != session_proof or source_snapshot(client) != before:
            deny("ORIGINAL_SOURCE_CHANGED_BEFORE_CAPSULE")
        recovery = {
            "schema": "WILSY-HR-ORIGINAL-RECOVERY/V1",
            "source_database": DATABASE,
            "source_candidate": {k: candidate[k] for k in CANDIDATE_FIELDS},
            "source_ciphertext_sha3_512": hashlib.sha3_512(bytes(profile["ciphertext"])).hexdigest(),
            "source_profile_actor": event["actor_principal_id"],
            "source_replay_verified": True,
            "applicant_fields": fields,
        }
        blob = seal_capsule(recovery, passphrase)
        path = write_capsule(Path.home().resolve() / "wilsy-hr-checkpoints", blob)
        if open_capsule(path.read_bytes(), passphrase) != recovery:
            deny("RECOVERY_CAPSULE_FILE_READBACK_FAILED")
        print("RECOVERY_CAPSULE_ENCRYPTED_READBACK_VERIFIED")
        print("CAPSULE_PATH=" + str(path))
        print("EOS_NOT_RESTARTED; RUNTIME_REPLACEMENT_NOT_AUTHORIZED")


if __name__ == "__main__":
    try:
        main()
    except RecoveryDenied as error:
        print("WILSY_RECOVERY_STOP: " + str(error), file=sys.stderr)
        sys.exit(1)
    except (Exception, KeyboardInterrupt):
        print("WILSY_RECOVERY_STOP: LOCAL_SOURCE_OR_CUSTODY_UNAVAILABLE", file=sys.stderr)
        sys.exit(1)

# ARTIFACT: scripts/hr_original_applicant_recovery_capsule.py
# VERSION: v1.0.4-REDACTED-REPLAY-DIAGNOSTICS
# AUTHORITY BOUNDARY: Exact original EOS replay only; no migration or independent profile grant.
# TENANT POSTURE: Fixed disposable original tenant, database, candidate and process.
# FAIL-CLOSED POSTURE: Divergent replay, missing evidence or unsafe local custody prevents capsule.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
