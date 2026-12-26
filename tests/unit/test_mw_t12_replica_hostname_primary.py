"""TITLE: MW-T12 standalone disposable Mongo readiness certificate.
VERSION: v1.2.0-STANDALONE-BACKUP-RESTORE-READINESS
AUTHORITY: WILSY OS release recovery governance.
EPITOME: Certify bounded readiness for the isolated standalone Mongo process
         used by the independent mongodump/mongorestore rehearsal.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_mw_t12_replica_hostname_primary.py
COLLABORATION / OWNERSHIP: Python EOS recovery programme.
CERTIFICATION / UPDATE DATE: 2026-12-26.
CHANGELOG: v1.2.0-STANDALONE-BACKUP-RESTORE-READINESS verifies the backup/restore rehearsal waits for Mongo ping without requiring unrelated replica-set election.
CHANGELOG: v1.1.0-BOUNDED-MONGO-SHELL-READINESS-CERT tests bounded retries for transient Docker shell failure without accepting a refused replica request.
CHANGELOG: v1.0.0-MW-T12-MONGO7-HOSTNAME-INIT-CERT covers success, invalid and rejected initiation with isolated synthetic shell mocks.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: No real Mongo, Docker, URI or secrets.
TENANT BOUNDARY: Does not touch any tenant or database.
AUTHORITY BOUNDARY: Source-only CI test; cannot certify full EOS recovery.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
import pytest
from tools.eos.ops import mw_t12_disposable_mongo_recovery as subject


def test_standalone_backup_restore_readiness_returns_after_successful_ping(monkeypatch):
    """The dump/restore drill needs a live daemon, not replica election."""
    calls = []
    monkeypatch.setattr(subject.time, "sleep", lambda _: pytest.fail("unexpected retry"))

    def observed(container, expression):
        calls.append((container, expression))
        assert expression == "db.adminCommand({ping:1}).ok"
        return "1"

    monkeypatch.setattr(subject, "mongo", observed)
    subject.standalone_ready("synthetic-owned-container")
    assert calls == [("synthetic-owned-container", "db.adminCommand({ping:1}).ok")]


def test_standalone_backup_restore_readiness_retries_transient_shell_failure(monkeypatch):
    """A temporary shell readiness failure is bounded and never certifies early."""
    seen = {"attempts": 0, "sleeps": 0}
    monkeypatch.setattr(
        subject.time, "sleep",
        lambda seconds: seen.__setitem__("sleeps", seen["sleeps"] + 1),
    )

    def observed(_container, expression):
        assert expression == "db.adminCommand({ping:1}).ok"
        seen["attempts"] += 1
        if seen["attempts"] < 3:
            raise subject.RecoveryGateError("DOCKER_MONGO_SHELL_FAILED")
        return "1"

    monkeypatch.setattr(subject, "mongo", observed)
    subject.standalone_ready("synthetic-container")
    assert seen == {"attempts": 3, "sleeps": 2}


def test_standalone_backup_restore_readiness_fails_closed_after_bound(monkeypatch):
    """An unavailable daemon cannot fabricate successful backup readiness."""
    seen = {"attempts": 0, "sleeps": 0}
    monkeypatch.setattr(
        subject.time, "sleep",
        lambda seconds: seen.__setitem__("sleeps", seen["sleeps"] + 1),
    )

    def observed(_container, expression):
        seen["attempts"] += 1
        raise subject.RecoveryGateError("DOCKER_MONGO_SHELL_FAILED")

    monkeypatch.setattr(subject, "mongo", observed)
    monkeypatch.setattr(
        subject, "_startup_failure",
        lambda _container: subject.RecoveryGateError("MONGO_START_UNAVAILABLE"),
    )
    with pytest.raises(subject.RecoveryGateError) as denied:
        subject.standalone_ready("synthetic-container")
    assert denied.value.code == "MONGO_START_UNAVAILABLE"
    assert seen == {"attempts": 45, "sleeps": 45}


# ARTIFACT: tests/unit/test_mw_t12_replica_hostname_primary.py
# VERSION: v1.2.0-STANDALONE-BACKUP-RESTORE-READINESS
# AUTHORITY BOUNDARY: Synthetic standalone readiness test only.
# TENANT POSTURE: No persistent or external tenant state.
# FAIL-CLOSED POSTURE: Missing Mongo readiness denies the rehearsal.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
