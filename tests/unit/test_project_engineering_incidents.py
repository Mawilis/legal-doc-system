"""Incident lifecycle and immutable source tests.
TITLE: WILSY OS Engineering Incident Certificate
VERSION: v1.0.1-INCIDENT-STANDALONE-CERT
AUTHORITY: Synthetic unit tests only.
EPITOME: Verify report, sequential transition, independent review and replay.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_project_engineering_incidents.py
COLLABORATION / OWNERSHIP: EOS Projects Engineering incidents.
CERTIFICATION / UPDATE DATE: 2026-12-14
CHANGELOG: v1.0.1-INCIDENT-STANDALONE-CERT uses a standalone synthetic collection rather than importing a different test module.
HISTORICAL CHANGELOG: v1.0.0-INCIDENT-LIFECYCLE-CERT verifies exact incident state and scope.
COMPLIANCE: AGENTS.md; POPIA section 19.
SECURITY / PRIVACY POSTURE: Mock source; no production data.
TENANT BOUNDARY: Synthetic exact project/tenant.
AUTHORITY BOUNDARY: No live permissions or provider action.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
import pytest
from fastapi import HTTPException

from copy import deepcopy
from types import SimpleNamespace
from pymongo.errors import DuplicateKeyError

PROJECT = "prj-" + "a"*48
SESSION = object()


class Collection:
    """Standalone fake collection; not Mongo transaction certification."""
    def __init__(self):
        self.rows = {}

    def find_one(self, query, *, session):
        assert session is SESSION
        row = self.rows.get(query["_id"])
        return deepcopy(row) if row and all(row.get(k)==v for k,v in query.items()) else None

    def insert_one(self,row,*,session):
        assert session is SESSION
        if row["_id"] in self.rows:
            raise DuplicateKeyError("duplicate")
        self.rows[row["_id"]] = deepcopy(row)

    def replace_one(self,query,row,*,session):
        if self.find_one(query,session=session) is None:
            return SimpleNamespace(matched_count=0)
        self.rows[row["_id"]] = deepcopy(row)
        return SimpleNamespace(matched_count=1)

from tools.eos.saas.projects import project_engineering_incidents as incidents

TASK = "ptk-" + "c"*48
APPROVAL = "par-" + "d"*48


def command(**changes):
    return {"incident_id":None,"expected_revision":0,"state":"REPORTED","title":"Service outage",
            "description":"Reported observation","severity":"HIGH","reason":"Reported by operator",
            "task_id":None,"approval_id":None,**changes}


def advance(row,state,**changes):
    return command(incident_id=row["incident_id"],expected_revision=row["revision"],state=state,
                   title=None,description=None,severity=None,**changes)


def save(store,key,payload,tenant="TENANT-A",verify=lambda prior,command:None):
    return incidents.apply_command(store,tenant=tenant,project=PROJECT,actor="OWNER-A",key=key,
                                   payload=payload,session=SESSION,verify=verify)


def test_incident_requires_sequential_reviewed_resolution_and_preserves_history():
    store=Collection()
    reported=save(store,"1",command())
    with pytest.raises(HTTPException) as error:
        save(store,"skip",advance(reported,"RESOLVED",approval_id=APPROVAL))
    assert error.value.status_code==409
    triaged=save(store,"2",advance(reported,"TRIAGED"))
    mitigating=save(store,"3",advance(triaged,"REMEDIATING",task_id=TASK))
    pending=save(store,"4",advance(mitigating,"AWAITING_REVIEW"))
    with pytest.raises(HTTPException) as error:
        save(store,"5",advance(pending,"RESOLVED",approval_id=APPROVAL))
    assert error.value.status_code==409
    resolved=save(store,"5",advance(pending,"RESOLVED",approval_id=APPROVAL),
                  verify=lambda prior,command:{"approval_id":APPROVAL,"scope":"EVIDENCE_REVIEWED_RESOLUTION_ONLY"})
    assert resolved["state"]=="RESOLVED" and resolved["revision"]==5
    assert save(store,"1",command())==reported
    assert incidents.read_revision(store,tenant="TENANT-A",project=PROJECT,
        incident=reported["incident_id"],revision=3,session=SESSION)==mitigating


def test_incident_replay_conflict_and_foreign_tenant_denied():
    store=Collection()
    reported=save(store,"1",command())
    with pytest.raises(HTTPException) as error:
        save(store,"1",command(title="Different report"))
    assert error.value.status_code==409
    with pytest.raises(HTTPException) as error:
        save(store,"2",advance(reported,"TRIAGED"),tenant="TENANT-B")
    assert error.value.status_code==404


# ARTIFACT: tests/unit/test_project_engineering_incidents.py
# VERSION: v1.0.1-INCIDENT-STANDALONE-CERT
# AUTHORITY BOUNDARY: Mock source only.
# TENANT POSTURE: Synthetic exact tenant/project.
# FAIL-CLOSED POSTURE: Skip, unreviewed resolution and foreign record denied.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
