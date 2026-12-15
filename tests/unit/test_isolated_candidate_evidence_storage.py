"""TITLE: Isolated candidate binary custody security certificate.
VERSION: v1.1.0-MANAGED-READINESS-PREFLIGHT-CERT
AUTHORITY: Disposable private filesystem tests; no live candidate mutation.
EPITOME: Exercise real AES-GCM bytes, restart persistence, identity, tamper, admission and reconciliation contracts.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_isolated_candidate_evidence_storage.py
COLLABORATION / OWNERSHIP: Isolated provider, canonical upload orchestration and reconciliation.
CERTIFICATION / UPDATE DATE: 2026-12-14
CHANGELOG: v1.1.0-MANAGED-READINESS-PREFLIGHT-CERT proves the managed provider readiness probe encrypts, reads back, verifies and removes only its opaque temporary object.
HISTORICAL CHANGELOG: v1.0.0-ENCRYPTED-PRACTICE-CERT establishes independent encrypted-byte verification and fail-closed scope tests.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic bytes only; keys never printed.
TENANT BOUNDARY: UUID synthetic test tenant and private test directory.
AUTHORITY BOUNDARY: No production IAM or business authority.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from dataclasses import replace
from datetime import datetime, timezone
import asyncio
import hashlib
import os
from pathlib import Path
from types import SimpleNamespace

import pytest

from tools.eos.engineering.isolated_candidate_evidence_storage import IsolatedCandidateEvidenceStorage, PROVIDER_ID
from tools.eos.saas.hr.candidate_evidence_storage import CandidateEvidenceWriteIntent, CandidateEvidenceProviderError, MAX_CHUNK_BYTES
from tools.eos.saas.hr.candidate_evidence_upload_orchestrator import CandidateEvidenceUploadOrchestrator
from tools.eos.saas.hr.candidate_evidence_upload_reconciliation import CandidateEvidenceUploadReconciler
from tools.eos.saas.hr.candidate_evidence_upload_attempt_registry import UploadAttemptStatus
from test_candidate_evidence_upload_orchestrator import MemoryRegistry, transaction, chunks
from test_candidate_evidence_upload_reconciliation import MemoryCustody

TENANT = 'browser-tenant-' + 'a' * 32
DATABASE = 'wilsy_l8_8m_r3_engineering_' + 'b' * 20
PAYLOAD = b'%PDF-1.4\nSynthetic evidence bytes for authenticated custody.\n%%EOF'


def intent(**changes):
    """Create an explicit synthetic immutable version intent, never a real candidate."""
    fields = dict(tenant_id=TENANT, candidate_id='CND-SYNTHETIC', evidence_id='EVD-SYNTHETIC', evidence_version_id='V1',
                  ingestion_reference='ING-SYNTHETIC', media_type='application/pdf', original_filename='synthetic.pdf', admitted_max_content_length=1024)
    fields.update(changes)
    return CandidateEvidenceWriteIntent(**fields)


def provider(tmp_path):
    """Create private test custody using actual persistent encryption."""
    return IsolatedCandidateEvidenceStorage(root=tmp_path.resolve()/'custody',tenant_id=TENANT,database_name=DATABASE)


def completed(storage):
    """Write, seal and independently inspect one real encrypted document."""
    scope=intent(); session=storage.begin(scope); storage.write_chunk(session,PAYLOAD)
    evidence=storage.complete(session)
    assert storage.inspect(scope,evidence)==evidence
    metadata=SimpleNamespace(**{field:getattr(scope,field) for field in ('tenant_id','candidate_id','evidence_id','evidence_version_id','ingestion_reference')},
        storage_provider_id=PROVIDER_ID, **{field:getattr(evidence,field) for field in ('storage_object_reference','object_version_reference','provider_integrity_reference','byte_length','content_digest_sha3_512')})
    return scope,session,evidence,metadata


def test_restart_preserves_encryption_key_bytes_digest_and_scope(tmp_path):
    storage=provider(tmp_path); scope,session,evidence,metadata=completed(storage)
    key=(tmp_path/'custody/key').read_bytes()
    for path in (tmp_path/'custody').rglob('*'):
        assert path.stat().st_mode & 0o077 == 0
        if path.is_file(): assert PAYLOAD not in path.read_bytes()
    resumed=provider(tmp_path)
    with resumed.read_verified_object(metadata) as readback:
        assert readback.read()==PAYLOAD
    assert evidence.byte_length==len(PAYLOAD)
    assert evidence.content_digest_sha3_512==hashlib.sha3_512(PAYLOAD).hexdigest()
    assert (tmp_path/'custody/key').read_bytes()==key
    with pytest.raises(CandidateEvidenceProviderError): resumed.abort(session)
    with pytest.raises(CandidateEvidenceProviderError): resumed.begin(scope)


def test_managed_readiness_preflight_proves_ciphertext_readback_without_business_object(tmp_path):
    storage = provider(tmp_path)
    before = sorted(path.name for path in (tmp_path / 'custody').iterdir())
    result = storage.preflight()
    after = sorted(path.name for path in (tmp_path / 'custody').iterdir())
    assert result == {
        'provider_id': PROVIDER_ID,
        'database_binding': DATABASE,
        'tenant_binding': TENANT,
        'encryption_key_custody': 'verified',
        'storage_readback': 'verified',
    }
    assert after == before == ['binding', 'key']


@pytest.mark.parametrize('filename',['part-00001','manifest','intent'])
def test_tamper_denies_readback(tmp_path,filename):
    storage=provider(tmp_path); _,_,evidence,metadata=completed(storage)
    target=tmp_path/'custody'/evidence.storage_object_reference/filename
    blob=target.read_bytes(); target.write_bytes(blob[:-1]+bytes([blob[-1]^1]))
    with pytest.raises(CandidateEvidenceProviderError): storage.read_verified_object(metadata)


@pytest.mark.parametrize('field,value',[('candidate_id','CND-FOREIGN'),('evidence_id','EVD-FOREIGN'),('evidence_version_id','V2'),
    ('tenant_id','browser-tenant-'+'c'*32),('content_digest_sha3_512','0'*128),('byte_length',1),('storage_provider_id','aws_s3')])
def test_exact_custody_binding_denies_substitution(tmp_path,field,value):
    storage=provider(tmp_path); _,_,_,metadata=completed(storage)
    setattr(metadata,field,value)
    with pytest.raises(CandidateEvidenceProviderError): storage.read_verified_object(metadata)


def test_missing_key_never_rotates_or_destroys_existing_store(tmp_path):
    storage=provider(tmp_path); completed(storage)
    (tmp_path/'custody/key').unlink()
    with pytest.raises(CandidateEvidenceProviderError,match='KEY_MISSING'): provider(tmp_path)
    assert not (tmp_path/'custody/key').exists()


def test_symlink_and_hardlinked_key_denied(tmp_path):
    storage=provider(tmp_path)
    key=tmp_path/'custody/key'; os.link(key,tmp_path/'other-key')
    with pytest.raises(CandidateEvidenceProviderError): provider(tmp_path)
    key.unlink(); key.symlink_to(tmp_path/'other-key')
    with pytest.raises(CandidateEvidenceProviderError): provider(tmp_path)


def test_path_traversal_and_foreign_tenant_are_not_provider_paths(tmp_path):
    storage=provider(tmp_path)
    with pytest.raises(CandidateEvidenceProviderError): storage.begin(intent(tenant_id='browser-tenant-'+'c'*32))
    with pytest.raises(Exception): intent(evidence_id='../../outside')
    link=tmp_path/'link'; link.symlink_to(tmp_path/'custody',target_is_directory=True)
    with pytest.raises(CandidateEvidenceProviderError): IsolatedCandidateEvidenceStorage(root=link,tenant_id=TENANT,database_name=DATABASE)


def test_chunk_bound_and_abort_preserve_no_completed_object(tmp_path):
    storage=provider(tmp_path); session=storage.begin(intent())
    with pytest.raises(CandidateEvidenceProviderError): storage.write_chunk(session,b'x'*1025)
    storage.write_chunk(session,b'part'); assert len(storage.list_multipart_uploads())==1
    storage.abort(session); assert storage.list_multipart_uploads()==[]
    with pytest.raises(CandidateEvidenceProviderError): storage.complete(session)


def test_store_cannot_be_rebound_to_another_tenant_or_database(tmp_path):
    provider(tmp_path)
    for fields in ({'tenant_id':'browser-tenant-'+'d'*32,'database_name':DATABASE},{'tenant_id':TENANT,'database_name':DATABASE+'other'}):
        with pytest.raises(CandidateEvidenceProviderError): IsolatedCandidateEvidenceStorage(root=tmp_path.resolve()/'custody',**fields)


def test_runtime_admission_requires_exact_live_database_and_no_cloud_credentials(tmp_path):
    env={'WILSY_HR_CANDIDATE_EVIDENCE_PROVIDER':PROVIDER_ID,'WILSY_ENGINEERING_TEST_MODE':'isolated','WILSY_ENV':'test','ENV':'development',
        'AWS_EC2_METADATA_DISABLED':'true','AWS_SHARED_CREDENTIALS_FILE':'/authorized/aws/credentials','AWS_CONFIG_FILE':'/authorized/aws/config',
        'WILSY_HR_CANDIDATE_EVIDENCE_CLOUD_ACCESS':'DENIED',
        'MONGODB_URI':'mongodb://127.0.0.1:27021/'+DATABASE+'?replicaSet=wilsyVendorCertRS',
        'WILSY_HR_CANDIDATE_EVIDENCE_DATABASE':DATABASE,'WILSY_HR_CANDIDATE_EVIDENCE_TENANT':TENANT,
        'WILSY_HR_CANDIDATE_EVIDENCE_ROOT':str(tmp_path.resolve()/'custody')}
    assert IsolatedCandidateEvidenceStorage.from_environment(database_name=DATABASE,environ=env).provider_id==PROVIDER_ID
    for change in ({'ENV':'production'},{'WILSY_ENV':'production'},{'AWS_ACCESS_KEY_ID':'synthetic-denied'},
        {'WILSY_ENGINEERING_TEST_MODE':''},{'MONGODB_URI':'mongodb://example.invalid/'+DATABASE},{'WILSY_HR_CANDIDATE_EVIDENCE_DATABASE':DATABASE+'other'}):
        with pytest.raises(CandidateEvidenceProviderError): IsolatedCandidateEvidenceStorage.from_environment(database_name=DATABASE,environ={**env,**change})


def test_orchestrator_records_actual_provider_and_reconciliation_recovers_committed_bytes(tmp_path):
    storage=provider(tmp_path); registry=MemoryRegistry(); custody=MemoryCustody()
    attempt_id,evidence=asyncio.run(CandidateEvidenceUploadOrchestrator(registry=registry,storage=storage,transaction=transaction).upload(
        intent=intent(),chunks=chunks(PAYLOAD),actor_principal_id='SYNTHETIC-HR',evidence_kind='CANDIDATE_PROFILE'))
    attempt=registry.rows[attempt_id]
    assert attempt.provider_id==PROVIDER_ID and attempt.status is UploadAttemptStatus.PROVIDER_VERIFIED
    registry.list_reconcilable=lambda **kwargs:tuple(registry.rows.values())
    result=CandidateEvidenceUploadReconciler(registry=registry,custody_registry=custody,storage=provider(tmp_path),transaction=transaction,
        reconciliation_actor_principal_id='SYNTHETIC-RECONCILER').run_once()
    assert result['custody_registered']==1
    assert custody.values[0][0].storage_provider_id==PROVIDER_ID
    assert registry.rows[attempt_id].status is UploadAttemptStatus.CUSTODY_REGISTERED


# ARTIFACT: test_isolated_candidate_evidence_storage.py
# VERSION: v1.1.0-MANAGED-READINESS-PREFLIGHT-CERT
# AUTHORITY BOUNDARY: Disposable cryptographic and provider tests only.
# TENANT POSTURE: Synthetic private scope; no production data.
# FAIL-CLOSED POSTURE: Missing bytes, keys or matching custody must fail.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
