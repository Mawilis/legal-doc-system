"""TITLE: WILSY EOS Founder Ownership Recovery Runtime Composition
VERSION: v1.0.0
AUTHORITY: Canonical EOS database, independently enrolled roots and source config.
EPITOME: Wire the existing recovery command to real signed-provider verification
and purpose-bound AWS public-key inspection without startup grants or root writes.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/auth/founder_owner_recovery_runtime.py
COLLABORATION / OWNERSHIP: Tenant router -> canonical database/session authority
-> signed provider -> existing ownership lifecycle -> atomic Founder repair.
CERTIFICATION / UPDATE DATE: 2026-11-30
CHANGELOG: v1.0.0 adds explicit environment/deployment composition and a read-only
reconciliation mode that remains available during external provider outages.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: No static AWS credential, provider token or claim log.
TENANT BOUNDARY: Canonical wilsy database and exact historical WILSY recovery only.
AUTHORITY BOUNDARY: Runtime can read independently enrolled roots but cannot
verify enrollment, enroll roots, adjudicate a case, fabricate source facts or
provision indexes/keys. ConfigMap/Secret values remain coordinates, never proof.
TRANSACTION BOUNDARY: Short caller-owned read transactions close before KMS or
HTTPS. The existing coordinator owns the separate atomic recovery transaction.
FINANCIAL AUTHORITY BOUNDARY: None; Kennel EOS exclusively.
"""
from __future__ import annotations

from datetime import datetime
import os
from typing import Any, Mapping

from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.auth.founder_owner_recovery_transaction import FounderOwnerRecoveryTransaction
from tools.eos.auth.tenant_ownership_evidence_registry import (
    TenantOwnershipEvidenceRegistry, HISTORY_COLLECTION, CURRENT_COLLECTION,
    EVIDENCE_INDEX, COMMAND_INDEX, TIMELINE_INDEX, CURRENT_INDEX,
)
from tools.eos.auth.tenant_ownership_kms import OwnershipKMSConfiguration, OwnershipKMSSigningProvider
from tools.eos.auth.tenant_ownership_lifecycle_command import TenantOwnershipLifecycleCommand
from tools.eos.auth.tenant_ownership_signed_provider import (
    HTTPSOwnershipClaimsSource, SignedTenantOwnershipEvidenceVerifier,
)
from tools.eos.auth.tenant_ownership_trust_root_registry import (
    GovernedTrustRootRegistry, ROOT_SCOPE, RECOVERY_SCOPE, TrustRootRecord,
)
from tools.eos.auth.tenant_ownership_verifier import (
    TenantOwnershipVerificationError, UnavailableTenantOwnershipEvidenceVerifier,
)
from tools.eos.kernel.db import get_database

VERSION = "v1.0.0"


class _RecoveryOnlyAdmission:
    """Explicitly reject unmounted genesis/transfer; recovery has separate proof."""

    def authorize_pretenant_provisioner(self, **kwargs: Any) -> object:
        raise TenantOwnershipVerificationError("FOUNDER_RECOVERY_ONLY")

    def authorize_current_owner(self, **kwargs: Any) -> object:
        raise TenantOwnershipVerificationError("FOUNDER_RECOVERY_ONLY")


def _require_indexes(database: Any) -> None:
    """Check exact uniqueness shapes read-only; requests never provision indexes."""
    required = {
        HISTORY_COLLECTION: {
            EVIDENCE_INDEX: [("tenant_id", 1), ("evidence_id", 1)],
            COMMAND_INDEX: [("tenant_id", 1), ("command_id", 1)],
            TIMELINE_INDEX: [("tenant_id", 1), ("revision", 1)],
        },
        CURRENT_COLLECTION: {CURRENT_INDEX: [("tenant_id", 1)]},
        "role_assignments": {"principal_tenant_role_assignment_unique": [
            ("principal_id", 1), ("tenant_id", 1), ("role_id", 1)]},
    }
    for collection, indexes in required.items():
        actual = database[collection].index_information()
        for name, keys in indexes.items():
            definition = actual.get(name, {})
            if definition.get("key") != keys or definition.get("unique") is not True:
                raise TenantOwnershipVerificationError("OWNERSHIP_RECOVERY_INDEX_PROVISIONING_REQUIRED")


def build_founder_owner_recovery(
    *, for_execution: bool, environment: Mapping[str, str] | None = None,
) -> FounderOwnerRecoveryTransaction:
    """Compose one exact recovery or provider-independent readback service.

    Reads the sole canonical EOS database, never an alternate URI or implicit
    tenant. Execution requires actual source config and independently enrolled
    roots; missing configuration denies. Readback never invokes the source,
    signs evidence or changes credentials/sessions. No positive decision caches.
    """
    env = os.environ if environment is None else environment
    database = get_database()
    if database is None or database.name != "wilsy":
        raise TenantOwnershipVerificationError("FOUNDER_RECOVERY_CANONICAL_DATABASE_REQUIRED")
    registry = TenantOwnershipEvidenceRegistry(database[HISTORY_COLLECTION], database[CURRENT_COLLECTION])
    roots = GovernedTrustRootRegistry(database, None, read_only=True)

    def root_reader(reference: str, at: datetime) -> TrustRootRecord | None:
        with database.client.start_session() as session:
            with session.start_transaction(read_concern=ReadConcern("snapshot"),
                                           write_concern=WriteConcern(w="majority", j=True),
                                           read_preference=ReadPreference.PRIMARY):
                return roots.current(reference, at=at, session=session)

    verifier: Any = UnavailableTenantOwnershipEvidenceVerifier()
    if for_execution:
        source = HTTPSOwnershipClaimsSource.from_environment(env)
        issuer_reference = env.get("WILSY_OWNERSHIP_ISSUER_ROOT", "")
        recovery_reference = env.get("WILSY_OWNERSHIP_RECOVERY_ROOT", "")
        region = env.get("WILSY_OWNERSHIP_KMS_REGION", "")
        try:
            import boto3
            from botocore.config import Config
            kms = boto3.client("kms", region_name=region,
                config=Config(connect_timeout=3, read_timeout=5,
                              retries={"total_max_attempts": 1}))
        except Exception as error:
            raise TenantOwnershipVerificationError("OWNERSHIP_KMS_CLIENT_UNAVAILABLE") from error
        issuer_keys = OwnershipKMSSigningProvider(
            configuration=OwnershipKMSConfiguration(
                env.get("WILSY_OWNERSHIP_ISSUER_KMS_KEY_ARN", ""), region, issuer_reference, ROOT_SCOPE),
            kms_client=kms, trust_root_reader=root_reader)
        recovery_keys = OwnershipKMSSigningProvider(
            configuration=OwnershipKMSConfiguration(
                env.get("WILSY_OWNERSHIP_RECOVERY_KMS_KEY_ARN", ""), region, recovery_reference, RECOVERY_SCOPE),
            kms_client=kms, trust_root_reader=root_reader)
        verifier = SignedTenantOwnershipEvidenceVerifier(
            source=source, issuer_keys=issuer_keys, recovery_keys=recovery_keys,
            trust_root_reader=root_reader, issuer_root_reference=issuer_reference,
            recovery_root_reference=recovery_reference)
        _require_indexes(database)
    lifecycle = TenantOwnershipLifecycleCommand(verifier=verifier, registry=registry,
        transfer_actor_authorizer=_RecoveryOnlyAdmission(),
        genesis_request_authorizer=_RecoveryOnlyAdmission(), trust_root_currentness=roots)
    return FounderOwnerRecoveryTransaction(database=database, lifecycle=lifecycle)


__all__ = ["VERSION", "build_founder_owner_recovery"]

# ARTIFACT: tools/eos/auth/founder_owner_recovery_runtime.py
# VERSION: v1.0.0
# AUTHORITY BOUNDARY: Read-only root/provider composition; no appointments, enrollment or grants at boot.
# TENANT POSTURE: Canonical wilsy database and fixed WILSY recovery only.
# FAIL-CLOSED POSTURE: Missing database, provider, key, root or uniqueness indexes deny execution.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
