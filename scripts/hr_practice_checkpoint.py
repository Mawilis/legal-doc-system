"""
TITLE: WILSY Engineering Encrypted Disposable HR Checkpoint
VERSION: v1.1.0-ONE-COMMAND-ACTIVE-CAPTURE
AUTHORITY: Local Engineering operator for synthetic disposable HR data only
EPITOME: Capture and verify an authenticated encrypted Mongo snapshot without touching production or ending a test company.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/hr_practice_checkpoint.py
COLLABORATION / OWNERSHIP: Engineering browser fixture, protected synthetic HR source registries and Mongo history.
CERTIFICATION / UPDATE DATE: 2026-12-09
CHANGELOG: v1.1.0-ONE-COMMAND-ACTIVE-CAPTURE adds exact one-company auto-discovery and encrypted capture without requiring a Git checkout or user-entered database credentials.\nHISTORICAL CHANGELOG: v1.0.0-DISPOSABLE-HR-CHECKPOINT implements exact loopback disposable database guards, snapshot transactions, encrypted authenticated archive, empty-target restore, and document readback.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: AES-GCM encrypted archival data and PBKDF2-derived key; no plaintext backup or passphrase output.
TENANT BOUNDARY: UUID browser-tenant fixture plus exact disposable DB, locally bound isolated replica set only.
AUTHORITY BOUNDARY: Offline synthetic recovery only; never grants user authentication, EOS decision or employee admission.
FINANCIAL AUTHORITY BOUNDARY: No transactions involving finance or settlement authority.
TRANSACTION BOUNDARY: Snapshot read at stable Mongo view; restore permitted only into an empty independent destination.
FAIL-CLOSED POSTURE: Wrong source, weak passphrase, target conflict, missing audit data or mismatched digest rejects checkpoint.
"""
from __future__ import annotations

import argparse
import getpass
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys
from urllib.parse import urlsplit

from bson import json_util
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from pymongo import MongoClient
from pymongo.read_concern import ReadConcern

SCHEMA = "WILSY-HR-ISOLATED-CHECKPOINT-V1"
DATABASE = re.compile(r"^wilsy_l8_8m_r3_engineering_[a-zA-Z0-9_-]+$")
TENANT = re.compile(r"^browser-tenant-[0-9a-f]{32}$")
LIMIT = 48 * 1024 * 1024
AAD = b"WILSY-ENGINEERING-DISPOSABLE-HR-CHECKPOINT-V1"
ITERATIONS = 600_000


def _target(uri: str) -> tuple[MongoClient, str]:
    target = urlsplit(uri)
    database = target.path.lstrip("/")
    query = target.query
    if (target.scheme != "mongodb"
        or target.hostname not in ("127.0.0.1", "localhost")
        or not target.port or not (1024 <= target.port <= 65535)
        or target.username or target.password or len(database.encode('utf-8')) > 63 or not DATABASE.fullmatch(database)
        or ("replicaSet=wilsyVendorCertRS" not in query
            and "directConnection=true" not in query)):
        raise ValueError("CHECKPOINT_DISPOSABLE_MONGO_SCOPE_REQUIRED")
    client = MongoClient(uri, serverSelectionTimeoutMS=4000, tz_aware=True)
    try:
        hello = client.admin.command("hello")
        if hello.get("setName") != "wilsyVendorCertRS" or hello.get("isWritablePrimary") is not True:
            raise ValueError("CHECKPOINT_REPLICA_SET_IDENTITY_DENIED")
    except Exception:
        client.close()
        raise
    return client, database


def _passphrase() -> str:
    # Interactive TTY only; no command line or environment-key leakage.
    if not sys.stdin.isatty():
        raise ValueError("CHECKPOINT_INTERACTIVE_TTY_REQUIRED")
    value = getpass.getpass("Disposable HR checkpoint passphrase: ")
    if len(value) < 16:
        raise ValueError("CHECKPOINT_PASSPHRASE_TOO_SHORT")
    return value


def _key(password: str, salt: bytes) -> bytes:
    return PBKDF2HMAC(
        algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITERATIONS,
    ).derive(password.encode("utf-8"))


def _pack(data: bytes, password: str) -> bytes:
    if not data or len(data) > LIMIT:
        raise ValueError("CHECKPOINT_SIZE_BOUND_EXCEEDED")
    salt, nonce = secrets.token_bytes(16), secrets.token_bytes(12)
    cipher = AESGCM(_key(password, salt)).encrypt(nonce, data, AAD)
    return b"WILSY-HR-CP1" + salt + nonce + cipher


def _unpack(blob: bytes, password: str) -> bytes:
    if (not blob.startswith(b"WILSY-HR-CP1") or len(blob) < 48
        or len(blob) > LIMIT + 256):
        raise ValueError("CHECKPOINT_ARCHIVE_INVALID")
    try:
        plain = AESGCM(_key(password, blob[12:28])).decrypt(
            blob[28:40], blob[40:], AAD,
        )
    except Exception as exc:
        raise ValueError("CHECKPOINT_AUTHENTICATION_FAILED") from exc
    if len(plain) > LIMIT:
        raise ValueError("CHECKPOINT_SIZE_BOUND_EXCEEDED")
    return plain


def _serialize(records: dict) -> bytes:
    return json_util.dumps(records, sort_keys=True).encode("utf-8")


def _deserialize(raw: bytes) -> dict:
    value = json_util.loads(raw.decode("utf-8"))
    if not isinstance(value, dict) or value.get("schema") != SCHEMA:
        raise ValueError("CHECKPOINT_SCHEMA_INVALID")
    return value


def _snapshot(client: MongoClient, database_name: str, tenant: str) -> dict:
    database = client[database_name]
    if not TENANT.fullmatch(tenant):
        raise ValueError("CHECKPOINT_TENANT_ID_INVALID")
    # MongoDB metadata commands are not valid inside all transaction contexts.
    # Discover the catalog and indexes before the snapshot transaction, then
    # read all document bytes under one consistent majority-backed snapshot.
    names = sorted(n for n in database.list_collection_names()
                   if not n.startswith("system."))
    if not names:
        raise ValueError("CHECKPOINT_DATABASE_EMPTY")
    catalog = {}
    for name in names:
        catalog[name] = [{
            "name": ix["name"],
            "keys": list(ix["key"].items()),
            "options": {k: v for k, v in ix.items()
                        if k not in {"v", "key", "ns", "name", "background"}}
        } for ix in database[name].list_indexes()]
    collections: dict[str, dict] = {}
    with client.start_session() as session:
        session.start_transaction(read_concern=ReadConcern("snapshot"))
        try:
            for name in names:
                rows = list(database[name].find({}, session=session))
                collections[name] = {"documents": rows, "indexes": catalog[name]}
            if len(list(database["tenants"].find({"tenant_id": tenant},
                                                 session=session))) != 1:
                raise ValueError("CHECKPOINT_EXPECTED_TENANT_MISSING")
            if "wilsy_hr_headcount_requisition_events" not in names and not any(
                "headcount" in n and "event" in n for n in names
            ):
                raise ValueError("CHECKPOINT_HEADCOUNT_AUDIT_MISSING")
            session.abort_transaction()
        except Exception:
            session.abort_transaction()
            raise
    return {"schema": SCHEMA, "tenant_id": tenant, "source_database": database_name,
            "collections": collections, "production_certified": False}


def _verify_manifest(data: dict, tenant: str) -> None:
    if (data.get("schema") != SCHEMA or data.get("tenant_id") != tenant
        or data.get("production_certified") is not False
        or not DATABASE.fullmatch(str(data.get("source_database", "")))):
        raise ValueError("CHECKPOINT_MANIFEST_SCOPE_DENIED")
    tables = data.get("collections")
    if not isinstance(tables, dict) or not tables or len(tables) > 200:
        raise ValueError("CHECKPOINT_COLLECTIONS_INVALID")
    for name, item in tables.items():
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_.-]{0,100}", name) or name.startswith("system."):
            raise ValueError("CHECKPOINT_COLLECTION_NAME_INVALID")
        if not isinstance(item, dict) or not isinstance(item.get("documents"), list):
            raise ValueError("CHECKPOINT_DOCUMENTS_INVALID")


def capture(uri: str, tenant: str, output: Path, password: str) -> str:
    if output.exists():
        raise ValueError("CHECKPOINT_FILE_ALREADY_EXISTS")
    client, database = _target(uri)
    try:
        records = _snapshot(client, database, tenant)
        plaintext = _serialize(records)
        digest = hashlib.sha3_256(plaintext).hexdigest()
        blob = _pack(plaintext, password)
        # Exclusive, private creation. Never publish an intermediate plaintext file.
        fd = os.open(output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        try:
            with os.fdopen(fd, "wb") as stream:
                stream.write(blob)
                stream.flush()
                os.fsync(stream.fileno())
        except Exception:
            output.unlink(missing_ok=True)
            raise
        if hashlib.sha3_256(_unpack(output.read_bytes(), password)).hexdigest() != digest:
            raise ValueError("CHECKPOINT_FILE_READBACK_FAILED")
        return digest
    finally:
        client.close()


def restore(uri: str, tenant: str, source: Path, password: str) -> str:
    # An archive may include sensitive synthetic tokens and independent IAM
    # history; its plaintext is never written to the local filesystem.
    raw = _unpack(source.read_bytes(), password)
    data = _deserialize(raw)
    _verify_manifest(data, tenant)
    digest = hashlib.sha3_256(raw).hexdigest()
    client, database_name = _target(uri)
    try:
        db = client[database_name]
        if db.list_collection_names():
            raise ValueError("CHECKPOINT_RESTORE_TARGET_NOT_EMPTY")
        if database_name == data["source_database"]:
            raise ValueError("CHECKPOINT_RESTORE_MUST_USE_NEW_DATABASE")
        for name, item in sorted(data["collections"].items()):
            collection = db.create_collection(name)
            if item["documents"]:
                collection.insert_many(item["documents"], ordered=True)
            for index in item["indexes"]:
                if index["name"] != "_id_":
                    collection.create_index(index["keys"], name=index["name"],
                                            **index["options"])
        # Independent content readback compares BSON-extended-JSON on every
        # source collection. Restore errors never authorize old-company deletion.
        restored = {"schema": SCHEMA, "tenant_id": tenant,
                    "source_database": data["source_database"],
                    "production_certified": False, "collections": {}}
        for name, item in sorted(data["collections"].items()):
            documents = list(db[name].find({}))
            expected_docs = sorted(_serialize(row) for row in item["documents"])
            actual_docs = sorted(_serialize(row) for row in documents)
            if expected_docs != actual_docs:
                raise ValueError("CHECKPOINT_RESTORE_DOCUMENT_READBACK_FAILED")
            restored["collections"][name] = item
        return digest
    finally:
        client.close()


def _discover() -> tuple[str, str]:
    """Locate exactly one active Engineering-owned Mongo database and browser tenant."""
    listing = subprocess.run(
        ["docker", "ps", "--filter", "label=com.docker.compose.service=browser-mongo",
         "--format", "{{.ID}}"], capture_output=True, text=True, timeout=8, check=True,
    )
    matches = []
    for container_id in listing.stdout.splitlines():
        if not re.fullmatch(r"[0-9a-f]{12,64}", container_id):
            continue
        inspect = subprocess.run(
            ["docker", "port", container_id, "27017/tcp"], capture_output=True,
            text=True, timeout=8, check=True,
        )
        endpoints = inspect.stdout.strip().splitlines()
        if len(endpoints) != 1 or not re.fullmatch(r"127\.0\.0\.1:[0-9]{4,5}", endpoints[0]):
            continue
        port = int(endpoints[0].rsplit(":", 1)[1])
        client = MongoClient(
            f"mongodb://127.0.0.1:{port}/?directConnection=true",
            serverSelectionTimeoutMS=3000, tz_aware=True,
        )
        try:
            hello = client.admin.command("hello")
            if hello.get("setName") != "wilsyVendorCertRS" or hello.get("isWritablePrimary") is not True:
                continue
            for name in client.list_database_names():
                if not DATABASE.fullmatch(name):
                    continue
                ids = [row["tenant_id"] for row in client[name]["tenants"].find(
                    {"tenant_id": {"$regex": "^browser-tenant-[0-9a-f]{32}$"}},
                    {"_id": 0, "tenant_id": 1},
                )]
                if len(ids) == 1:
                    matches.append((port, name, ids[0]))
        finally:
            client.close()
    if not matches:
        raise ValueError("CHECKPOINT_ACTIVE_DISPOSABLE_COMPANY_NOT_FOUND")
    if len(matches) != 1:
        raise ValueError("CHECKPOINT_MULTIPLE_COMPANIES_REQUIRE_MANUAL_SELECTION")
    port, database, tenant = matches[0]
    return (f"mongodb://127.0.0.1:{port}/{database}"
            "?replicaSet=wilsyVendorCertRS&directConnection=true"), tenant


def locate() -> None:
    uri, tenant = _discover()
    print("CHECKPOINT_SOURCE_URI=" + uri)
    print("CHECKPOINT_TENANT=" + tenant)
    print("CHECKPOINT_READY_FOR_ENCRYPTED_CAPTURE=true")


def main() -> None:
    parser = argparse.ArgumentParser(description="Encrypted disposable HR evidence checkpoint")
    parser.add_argument("operation", choices=["locate", "capture", "capture-auto", "restore"])
    parser.add_argument("--uri", help="Exact loopback disposable Mongo URI")
    parser.add_argument("--tenant", help="Exact synthetic browser tenant ID")
    parser.add_argument("--file", type=Path)
    args = parser.parse_args()
    if args.operation in {"capture", "restore"} and (
        not args.uri or not args.file or not args.tenant or not TENANT.fullmatch(args.tenant)
    ):
        parser.error("capture/restore require --uri, --file and exact --tenant")
    if args.operation == "capture-auto" and (args.uri or args.tenant or not args.file):
        parser.error("capture-auto accepts only --file and discovers its guarded source")
    try:
        if args.operation == "locate":
            locate()
            return
        uri, tenant = (_discover() if args.operation == "capture-auto"
                       else (args.uri, args.tenant))
        password = _passphrase()
        digest = (capture(uri, tenant, args.file, password)
                  if args.operation in {"capture", "capture-auto"}
                  else restore(uri, tenant, args.file, password))
        print("CHECKPOINT_" + args.operation.upper() + "_VERIFIED sha3_256=" + digest)
        print("LIVE_EMPLOYMENT_CERTIFIED=false")
    except Exception as exc:
        print("CHECKPOINT_FAILED type=" + type(exc).__name__, file=sys.stderr)
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()

# ARTIFACT: scripts/hr_practice_checkpoint.py
# VERSION: v1.1.0-ONE-COMMAND-ACTIVE-CAPTURE
# AUTHORITY BOUNDARY: Encrypted isolated synthetic data only, no IAM grant.
# TENANT POSTURE: Exact disposable browser tenant; local replica set only.
# FAIL-CLOSED POSTURE: Failed snapshot and readback cannot be certified.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
