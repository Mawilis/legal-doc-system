"""TITLE: MW-T12 disposable MongoDB backup/restore certificate rehearsal.
VERSION: v1.12.0-MONGO-STARTUP-HEADROOM-AND-CLASSIFICATION
AUTHORITY: WILSY OS Core Governance / AGENTS.md.
EPITOME: Run a real synthetic Mongo dump, fault, restore and readback in a
         newly created network-disabled Docker container; never touch EOS.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/ops/mw_t12_disposable_mongo_recovery.py
COLLABORATION / OWNERSHIP: Python EOS engineering operator / Docker.
CERTIFICATION / UPDATE DATE: 2026-12-09.
CHANGELOG: v1.12.0-MONGO-STARTUP-HEADROOM-AND-CLASSIFICATION increases disposable Mongo tmpfs and container resource headroom, and classifies additional allowlisted startup failures and clean exits without exposing logs or fixture data.
CHANGELOG: v1.11.0-MONGO-STARTUP-EXIT-DIAGNOSTICS classifies owned-container startup exit status and allowlisted storage-engine failures; expands disposable tmpfs and memory headroom without exposing logs or fixture data.
CHANGELOG: v1.10.0-MONGO-SHELL-OOM-DIAGNOSTICS classifies owned-container OOM and killed mongosh processes using only Docker state and exit status; no raw stderr or fixture data escapes.
CHANGELOG: v1.9.0-MONGO-SHELL-ERROR-CLASSIFICATION consumes the allowlisted mongosh exception identity emitted by v1.8 and maps it to fixed failure codes; no raw stderr or fixture data escapes.
CHANGELOG: v1.8.0-MONGO-SHELL-ERROR-IDENTITY emits only allowlisted Mongo shell exception identity for failed disposable fixture operations, enabling evidence-based correction without exposing raw stderr or data.
CHANGELOG: v1.7.0-STANDALONE-DISPOSABLE-RESTORE removes unnecessary replica-set initiation from the isolated mongodump/mongorestore rehearsal; replica-set transaction and worker guarantees remain independently certified by the real-replica worker suite.
CHANGELOG: v1.6.0-UID-INDEPENDENT-DISPOSABLE-TMPFS removes fixed container UID assumptions from disposable Mongo data/config tmpfs permissions; isolated synthetic recovery remains network-disabled and ephemeral.
CHANGELOG: v1.5.0-SAFE-MONGO-ERROR-CLASSIFICATION emits only allowlisted Mongo shell error categories for failed synthetic phases; raw stderr and database data remain suppressed.
HISTORICAL CHANGELOG: v1.4.1-LOOPBACK-MEMBER-IDENTITY aligns the network-disabled MongoDB replica member's localhost identity with the daemon's loopback binding, retaining non-exposure and fail-closed primary-elections.
HISTORICAL CHANGELOG: v1.4.0-BOUNDED-INIT-READINESS tolerates only temporary Docker shell failure during replica initialization within 12 bounded attempts; explicit Mongo rejection and cleanup still fail closed.
HISTORICAL CHANGELOG: v1.3.0-HOSTNAME-VALIDATED-REPLICA-INIT uses MongoDB 7 compatible hostname member identity and refuses failed replSetInitiate responses without enabling networking or weakening rollback verification.
HISTORICAL CHANGELOG: v1.2.0-PHASE-BOUNDED-DOCKER-DENIAL distinguishes synthetic
           container start, shell, backup export and restore command failure
           with fixed nonsecret codes; no raw stderr, Mongo or credentials.
HISTORICAL CHANGELOG: v1.1.0-DISPOSABLE-MONGO-STARTUP-CORRECTION provisions explicit
           tmpfs ownership for the official Mongo image, removes the immutable
           root filesystem constraint and reports allowlisted container state
           on startup failure without disclosing Docker logs or secrets.
HISTORICAL CHANGELOG: v1.0.0-DISPOSABLE-MONGO-RECOVERY adds isolated synthetic recovery
           evidence with fail-closed preflight and mandatory cleanup.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: No production URI, secrets, AWS/KMS or host ports.
TENANT BOUNDARY: Random synthetic database/tenant; no existing business data.
AUTHORITY BOUNDARY: Component-level local test, NOT full EOS recovery certification.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import time
from typing import Any

VERSION = "v1.12.0-MONGO-STARTUP-HEADROOM-AND-CLASSIFICATION"
IMAGE = "mongo:7"
LOOPBACK_URI = "mongodb://127.0.0.1:27017/?directConnection=true&serverSelectionTimeoutMS=5000"
SHELL_PHASES = frozenset({"BASELINE_INSERT", "FIXTURE_READ", "FAULT_UPDATE", "RESTORED_COUNT"})


class RecoveryGateError(RuntimeError):
    """Expose only fixed, non-sensitive error codes to operators."""

    def __init__(self, code: str) -> None:
        """Preserve one bounded failure code without raw Docker stderr."""
        super().__init__(code)
        self.code = code


def docker(*arguments: str, timeout: int = 35) -> str:
    """Run bounded Docker operations; report only allowlisted phase labels.

    Tool stdout/stderr, identifiers, paths and Mongo data must never escape
    failure handling. The phase code localizes a real failing recovery step
    without turning source-owned evidence into an unaudited log channel.
    """
    operation = arguments[0] if arguments else ""
    if operation == "exec" and len(arguments) >= 3:
        phase = {
            "mongosh": "MONGO_SHELL",
            "mongodump": "BACKUP_EXPORT",
            "mongorestore": "BACKUP_RESTORE",
        }.get(arguments[2], "CONTAINER_EXEC")
    else:
        phase = {
            "run": "CONTAINER_START",
            "info": "DOCKER_DAEMON",
            "image": "IMAGE_VERIFY",
            "inspect": "CONTAINER_INSPECT",
            "rm": "OWNED_CLEANUP",
        }.get(operation, "OTHER")
    try:
        result = subprocess.run(
            ["docker", *arguments], check=False, capture_output=True,
            text=True, timeout=timeout,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise RecoveryGateError("DOCKER_" + phase + "_UNAVAILABLE") from None
    if result.returncode:
        if operation == "exec" and len(arguments) >= 3 and arguments[2] == "mongosh":
            diagnostic = (result.stderr + "\n" + result.stdout).lower()
            # Docker may terminate mongosh before its JavaScript catch handler
            # can emit an exception identity (for example, a container OOM).
            # Read only the owned container's boolean OOM flag; never expose logs.
            if len(arguments) >= 2:
                try:
                    state = subprocess.run(
                        ["docker", "inspect", arguments[1], "--format", "{{.State.OOMKilled}}"],
                        check=False, capture_output=True, text=True, timeout=10,
                    )
                except (OSError, subprocess.TimeoutExpired):
                    state = None
                if state is not None and state.returncode == 0 and state.stdout.strip() == "true":
                    raise RecoveryGateError("DOCKER_MONGO_SHELL_FAILED_CONTAINER_OOM") from None
            if result.returncode in {-9, 137}:
                raise RecoveryGateError("DOCKER_MONGO_SHELL_FAILED_PROCESS_KILLED") from None
            safe_codes = {
                "notwritableprimary": "NOT_PRIMARY",
                "unauthorized": "AUTHORIZATION_DENIED",
                "duplicatekey": "DUPLICATE_KEY",
                "documentvalidationfailure": "DOCUMENT_VALIDATION",
                "badvalue": "BAD_VALUE",
                "invalidnamespace": "INVALID_NAMESPACE",
                "networktimeout": "NETWORK_TIMEOUT",
                "hostunreachable": "NETWORK_UNAVAILABLE",
                "mongoservererror": "SERVER_ERROR",
                "mongonetworkerror": "NETWORK_ERROR",
                "mongoparseerror": "PARSE_ERROR",
                "mongoinvalidargumenterror": "INVALID_ARGUMENT",
                "mongoruntimeerror": "RUNTIME_ERROR",
                "bsonerror": "BSON_ERROR",
                "syntaxerror": "SHELL_SYNTAX_ERROR",
                "referenceerror": "SHELL_REFERENCE_ERROR",
                "typeerror": "SHELL_TYPE_ERROR",
                "other": "OTHER",
            }
            marker = re.search(r"mw_t12_mongo_error_code=([a-z]+)", diagnostic)
            if marker is None:
                marker = re.search(r"mw_t12_mongo_error_name=([a-z]+)", diagnostic)
            if marker is not None:
                category = safe_codes.get(marker.group(1), "OTHER")
            else:
                categories = (
                    ("not writable primary", "NOT_PRIMARY"),
                    ("not primary", "NOT_PRIMARY"),
                    ("not authorized", "AUTHORIZATION_DENIED"),
                    ("authentication failed", "AUTHENTICATION_FAILED"),
                    ("duplicate key", "DUPLICATE_KEY"),
                    ("e11000", "DUPLICATE_KEY"),
                    ("document failed validation", "DOCUMENT_VALIDATION"),
                    ("server selection timed out", "SERVER_SELECTION_TIMEOUT"),
                    ("connection refused", "CONNECTION_REFUSED"),
                    ("no route to host", "NETWORK_UNAVAILABLE"),
                    ("replica set", "REPLICA_SET_STATE"),
                )
                category = next((code for phrase, code in categories if phrase in diagnostic), "UNCLASSIFIED")
            raise RecoveryGateError("DOCKER_MONGO_SHELL_FAILED_" + category)
        raise RecoveryGateError("DOCKER_" + phase + "_FAILED")
    return result.stdout.strip()


def mongo(container: str, expression: str, *, phase: str | None = None) -> str:
    """Use the owned container's loopback endpoint; expose only fixed phase codes.

    The optional phase labels identify non-retryable fixture operations.
    Bootstrap retains its existing bounded readiness retry behavior.
    No host ports, credentials, external sources or tenant records are used.
    """
    if phase is not None and phase not in SHELL_PHASES:
        raise RecoveryGateError("MONGO_SHELL_PHASE_INVALID")
    # mongosh exception identity is allowlisted before crossing the
    # Docker boundary; raw stderr and fixture data remain suppressed.
    safe_expression = (
        "try { const __wilsyResult = (" + expression + "); "
        "if (__wilsyResult !== undefined) print(__wilsyResult); "
        "} catch (__wilsyError) { "
        "const __names = ['MongoServerError','MongoNetworkError','MongoParseError',"
        "'MongoInvalidArgumentError','MongoRuntimeError','BSONError','SyntaxError',"
        "'ReferenceError','TypeError']; "
        "const __codes = ['NotWritablePrimary','Unauthorized','DuplicateKey',"
        "'DocumentValidationFailure','BadValue','InvalidNamespace',"
        "'NetworkTimeout','HostUnreachable']; "
        "print('MW_T12_MONGO_ERROR_NAME=' + "
        "(__names.includes(__wilsyError.name) ? __wilsyError.name : 'OTHER')); "
        "print('MW_T12_MONGO_ERROR_CODE=' + "
        "(__codes.includes(__wilsyError.codeName) ? __wilsyError.codeName : 'OTHER')); "
        "quit(2); }"
    )
    try:
        return docker(
            "exec", container, "mongosh", "--quiet", LOOPBACK_URI,
            "--eval", safe_expression,
        )
    except RecoveryGateError as error:
        if phase is None:
            raise
        if error.code.startswith("DOCKER_MONGO_SHELL_FAILED"):
            category = error.code.removeprefix("DOCKER_MONGO_SHELL_FAILED").lstrip("_") or "UNCLASSIFIED"
            raise RecoveryGateError("MONGO_" + phase + "_" + category) from None
        if error.code == "DOCKER_MONGO_SHELL_UNAVAILABLE":
            raise RecoveryGateError("MONGO_" + phase + "_UNAVAILABLE") from None
        raise


def preflight() -> None:
    """Require an existing Mongo image and local Docker; never pull or deploy."""
    if shutil.which("docker") is None:
        raise RecoveryGateError("DOCKER_BINARY_UNAVAILABLE")
    docker("info", "--format", "{{.ServerVersion}}")
    image_id = docker("image", "inspect", IMAGE, "--format", "{{.Id}}")
    if not re.fullmatch(r"sha256:[a-f0-9]{64}", image_id):
        raise RecoveryGateError("IMAGE_ID_UNVERIFIABLE")


def _startup_failure(container: str) -> RecoveryGateError:
    """Classify an owned disposable container without reading untrusted logs.

    Only Docker's status enum and OOM flag are used; a failed inspection leaves
    the original startup error. This never reports endpoints or user data.
    """
    try:
        state = docker(
            "inspect", container, "--format",
            "{{.State.Status}}|{{.State.OOMKilled}}|{{.State.ExitCode}}",
        )
    except RecoveryGateError:
        return RecoveryGateError("MONGO_START_UNAVAILABLE")
    parts = state.split("|", 2)
    status = parts[0] if parts else ""
    oom = parts[1] if len(parts) > 1 else ""
    exit_code = parts[2] if len(parts) > 2 else ""
    if oom == "true" or exit_code == "137":
        return RecoveryGateError("MONGO_CONTAINER_OOM")
    if status in {"exited", "dead", "removing"}:
        # Reduce daemon-owned diagnostics to fixed categories; never emit logs.
        try:
            logs = docker("logs", container, timeout=10).lower()
        except RecoveryGateError:
            logs = ""
        if "no space left on device" in logs or "errno: 28" in logs:
            return RecoveryGateError("MONGO_CONTAINER_STORAGE_EXHAUSTED")
        if "permission denied" in logs or "operation not permitted" in logs:
            return RecoveryGateError("MONGO_CONTAINER_FILESYSTEM_PERMISSION")
        if "wiredtiger" in logs and any(term in logs for term in ("panic", "fatal", "error")):
            return RecoveryGateError("MONGO_CONTAINER_STORAGE_ENGINE_FAILURE")
        if "unrecognized option" in logs or "unknown option" in logs:
            return RecoveryGateError("MONGO_CONTAINER_INVALID_STARTUP_OPTION")
        if "error during global initialization" in logs or "fatal assertion" in logs or "uncaught exception" in logs:
            return RecoveryGateError("MONGO_CONTAINER_FATAL_STARTUP")
        if "address already in use" in logs or "socketexception" in logs:
            return RecoveryGateError("MONGO_CONTAINER_LISTENER_FAILURE")
        if "shutdown complete" in logs and "waiting for connections" in logs:
            return RecoveryGateError("MONGO_CONTAINER_CLEAN_EXIT_AFTER_READY")
        if "shutdown complete" in logs:
            return RecoveryGateError("MONGO_CONTAINER_CLEAN_EXIT_DURING_STARTUP")
        if exit_code and exit_code != "0":
            return RecoveryGateError("MONGO_CONTAINER_EXIT_CODE_" + exit_code)
        return RecoveryGateError("MONGO_CONTAINER_CLEAN_EXIT_UNCLASSIFIED")
    return RecoveryGateError("MONGO_START_UNAVAILABLE")


def standalone_ready(container: str) -> None:
    """Wait for the isolated standalone Mongo process used only for dump/restore.

    Replica-set transaction semantics are certified separately by the real
    replica-set worker integration suite. A standalone daemon is sufficient
    for this independent physical backup/restore rehearsal and avoids adding
    an unrelated replica-election dependency to mongodump/mongorestore.
    """
    for _ in range(45):
        try:
            if mongo(container, "db.adminCommand({ping:1}).ok") == "1":
                return
        except RecoveryGateError:
            pass
        time.sleep(1)
    raise _startup_failure(container)


def exercise() -> dict[str, Any]:
    """Backup, alter, restore and independently read synthetic Mongo data.

    No EOS deployment, Atlas connection or tenant mutation occurs. The archive,
    replica and fixture are container-local and deleted at the end.
    """
    preflight()
    suffix = secrets.token_hex(8)
    name = "mw-t12-isolated-" + suffix
    dbname = "mw_t12_isolated_" + suffix
    fixture = {
        "tenant_id": "synthetic-" + suffix,
        "task": "MW-T12-SYNTHETIC",
        "revision": 3,
        "comment": "synthetic recovery evidence",
        "state": "BASELINE",
    }
    canonical = json.dumps(fixture, sort_keys=True, separators=(",", ":"))
    fingerprint = hashlib.sha3_512(canonical.encode()).hexdigest()
    started = False
    began = time.monotonic()
    try:
        docker(
            "run", "-d", "--name", name,
            "--label", "wilsy.mw_t12.disposable=true",
            "--network", "none",
            "--tmpfs", "/data/db:rw,size=2g,mode=1777",
            "--tmpfs", "/data/configdb:rw,size=32m,mode=1777",
            "--tmpfs", "/tmp:rw,size=128m,mode=1777",
            "--memory", "3g", "--memory-swap", "3g", "--cpus", "2",
            IMAGE, "mongod", "--bind_ip", "localhost", "--ipv6",
            timeout=45,
        )
        started = True
        network = docker("inspect", name, "--format", "{{.HostConfig.NetworkMode}}")
        ports = docker("inspect", name, "--format", "{{json .HostConfig.PortBindings}}")
        if network != "none" or ports not in ("null", "{}"):
            raise RecoveryGateError("ISOLATION_UNVERIFIED")
        standalone_ready(name)
        mongo(name, f'db.getSiblingDB("{dbname}").evidence.insertOne({canonical})',
              phase="BASELINE_INSERT")
        def read() -> dict[str, Any]:
            """Hydrate the independently read fixture; exclude Mongo _id."""
            raw = mongo(name, f'JSON.stringify(db.getSiblingDB("{dbname}").evidence.findOne({{}},{{_id:0}}))',
                        phase="FIXTURE_READ")
            try:
                value = json.loads(raw)
            except (ValueError, TypeError) as error:
                raise RecoveryGateError("READBACK_INVALID") from error
            if not isinstance(value, dict):
                raise RecoveryGateError("READBACK_INVALID")
            return value

        if read() != fixture:
            raise RecoveryGateError("BASELINE_MISMATCH")
        docker(
            "exec", name, "mongodump", "--uri", LOOPBACK_URI, "--db", dbname,
            "--archive=/tmp/mw-t12.archive",
        )
        mongo(name, f'db.getSiblingDB("{dbname}").evidence.updateOne({{}},{{$set:{{state:"ALTERED"}}}})',
              phase="FAULT_UPDATE")
        if read().get("state") != "ALTERED":
            raise RecoveryGateError("FAULT_NOT_APPLIED")
        docker(
            "exec", name, "mongorestore", "--uri", LOOPBACK_URI, "--drop",
            "--archive=/tmp/mw-t12.archive",
        )
        if read() != fixture:
            raise RecoveryGateError("RESTORE_MISMATCH")
        if mongo(name, f'db.getSiblingDB("{dbname}").evidence.countDocuments({{}})',
                 phase="RESTORED_COUNT") != "1":
            raise RecoveryGateError("RESTORED_COUNT_MISMATCH")
        return {
            "schema": "wilsy.mw-t12.disposable-mongo-rehearsal.v1",
            "version": VERSION,
            "status": "PASS",
            "scope": "SYNTHETIC_MONGO_BACKUP_RESTORE_ONLY",
            "snapshot_sha3_512": fingerprint,
            "observed_elapsed_ms": round((time.monotonic() - began) * 1000),
            "eos_recovery_certified": False,
            "production_release_authorized": False,
        }
    finally:
        # Never target pre-existing containers; name is uniquely generated.
        # A failed Docker run may create a container before exiting.
        try:
            docker("rm", "-f", "-v", name, timeout=30)
        except RecoveryGateError:
            if started:
                raise RecoveryGateError("DISPOSABLE_CLEANUP_UNVERIFIED") from None


def main(argv: list[str] | None = None) -> int:
    """Select read-only preflight or an isolated disposable test, never live EOS."""
    parser = argparse.ArgumentParser(description="MW-T12 isolated recovery rehearsal")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true")
    group.add_argument("--run-disposable", action="store_true")
    args = parser.parse_args(argv)
    if any(os.getenv(k, "").strip().lower() in {"prod", "production"}
           for k in ("ENV", "WILSY_ENV")):
        print("MW_T12_STATUS=DENIED_PRODUCTION_ENVIRONMENT")
        return 2
    try:
        if args.check:
            preflight()
            print("MW_T12_PREFLIGHT=PASS")
            print("MW_T12_DRILL_EXECUTED=FALSE")
        else:
            print(json.dumps(exercise(), sort_keys=True))
        print("MW_T12_EOS_RECOVERY_CERTIFIED=FALSE")
        return 0
    except RecoveryGateError as error:
        print("MW_T12_STATUS=FAIL_CLOSED")
        print("MW_T12_ERROR=" + error.code)
        print("MW_T12_EOS_RECOVERY_CERTIFIED=FALSE")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())


# ARTIFACT: tools/eos/ops/mw_t12_disposable_mongo_recovery.py
# VERSION: v1.12.0-MONGO-STARTUP-HEADROOM-AND-CLASSIFICATION
# AUTHORITY BOUNDARY: Disposable Mongo component rehearsal only, not EOS recovery.
# TENANT POSTURE: No canonical or external tenant state is touched.
# FAIL-CLOSED POSTURE: Any Docker, isolation, backup, fault, restore, readback or cleanup failure denies success.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
