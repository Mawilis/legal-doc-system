"""Governed hosted execution boundary certificate.
TITLE: WILSY OS Engineering Workflow Execution Tests
VERSION: v1.2.0-PROVIDER-RELEASE-PROTECTION-CERT
AUTHORITY: Synthetic unit tests only.
EPITOME: Test enrollment isolation, exact target dispatch, single-use approval and readback.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_engineering_github_workflow_execution.py
COLLABORATION / OWNERSHIP: Engineering provider and Projects.
CERTIFICATION / UPDATE DATE: 2026-12-14
CHANGELOG: v1.2.0-PROVIDER-RELEASE-PROTECTION-CERT tests independently protected deployment and rollback target dispatch and denial.
HISTORICAL CHANGELOG: v1.1.0-EXACT-HOSTED-SCENARIO-CERT verifies named scenario enrollment and command fingerprint binding.
HISTORICAL CHANGELOG: v1.0.0-EXACT-WORKFLOW-EXECUTION-CERT verifies provider, target, claim and unknown-state isolation.
COMPLIANCE: AGENTS.md; POPIA section 19.
SECURITY / PRIVACY POSTURE: Mock HTTP and collection only; no live credentials.
TENANT BOUNDARY: Synthetic exact tenant/project/repository.
AUTHORITY BOUNDARY: No external workflow or real provider action.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from copy import deepcopy
import json
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from tools.eos.engineering import github_workflow_execution as execution

TENANT="TENANT-A"
PROJECT="prj-"+"a"*48
RECORD={"tenant_id":TENANT,"project_id":PROJECT,"record_id":"ecr-"+"b"*48,
        "revision":1,"kind":"REPOSITORY","state":"ACTIVE","reference":"https://github.com/acme/plant"}
BINDING={**{key:RECORD[key] for key in ("tenant_id","project_id","record_id","revision")},
         "repository_id":8,"installation_id":7,"repository":"acme/plant"}
SHA="c"*40
TARGET={**{key:BINDING[key] for key in ("tenant_id","project_id","record_id","revision","repository_id")},
        "operation":"CI","workflow_id":9,"workflow_path":".github/workflows/ci.yml",
        "tag":"wilsy-execution-"+SHA,"head_sha":SHA,"environment":None,"artifact_digest":None,
        "hosted_execution_authorized":True,"protected_ref_certified":True,"scenario":None}
SESSION=object()
APPROVAL="par-"+"d"*48


class Collection:
    def __init__(self):
        self.rows={}

    def find_one(self,query,*,session):
        assert session is SESSION
        row=self.rows.get(query["_id"])
        return deepcopy(row) if row and all(row.get(k)==v for k,v in query.items()) else None

    def insert_one(self,row,*,session):
        assert session is SESSION
        assert row["_id"] not in self.rows
        self.rows[row["_id"]]=deepcopy(row)

    def replace_one(self,query,row,*,session):
        assert session is SESSION
        old=self.rows.get(query["_id"])
        if old is None or old["record"]["fingerprint"]!=query["record.fingerprint"]:
            return SimpleNamespace(matched_count=0)
        self.rows[row["_id"]]=deepcopy(row)
        return SimpleNamespace(matched_count=1)


def enroll(monkeypatch, targets=None):
    monkeypatch.setenv("WILSY_ENGINEERING_GITHUB_BINDINGS",json.dumps([BINDING]))
    monkeypatch.setenv("WILSY_ENGINEERING_GITHUB_EXECUTION_BINDINGS",json.dumps([TARGET] if targets is None else targets))
    return execution.targets(RECORD)


def test_exact_enrollment_and_independent_approval_binding(monkeypatch):
    target=enroll(monkeypatch)[0]
    assert execution.select_target(RECORD,target["target_fingerprint"])==target
    assert execution.approval_rationale(target,"a"*128)!=execution.approval_rationale(target,"b"*128)
    with pytest.raises(HTTPException):
        execution.targets({**RECORD,"tenant_id":"TENANT-B"})
    with pytest.raises(HTTPException):
        execution.targets({**RECORD,"revision":2})
    with pytest.raises(HTTPException):
        enroll(monkeypatch,[{**TARGET,"protected_ref_certified":False}])
    with pytest.raises(HTTPException):
        enroll(monkeypatch,[{**TARGET,"operation":"DEPLOY"}])


def test_hosted_scenario_is_part_of_exact_approval(monkeypatch):
    first=enroll(monkeypatch,[{**TARGET,"operation":"SCENARIO","scenario":"pos-operations"}])[0]
    second=enroll(monkeypatch,[{**TARGET,"operation":"SCENARIO","scenario":"projects-delivery"}])[0]
    assert first["target_fingerprint"]!=second["target_fingerprint"]
    with pytest.raises(HTTPException):
        enroll(monkeypatch,[{**TARGET,"operation":"SCENARIO","scenario":"../shell"}])
    with pytest.raises(HTTPException):
        enroll(monkeypatch,[{**TARGET,"operation":"SCENARIO"}])


def test_dispatch_exact_workflow_and_tag_then_read_only_observation(monkeypatch):
    target=enroll(monkeypatch)[0]
    command="ewc-"+"e"*64
    root="/repos/acme/plant"
    calls=[]
    token_calls=[]
    def token(client,record,deadline,*,write):
        token_calls.append(write)
        return "synthetic-token",root,8
    monkeypatch.setattr(execution,"_token",token)
    def request(client,method,path,token,deadline,payload=None):
        calls.append((method,path,payload))
        if path.endswith("/dispatches"):
            return {"workflow_run_id":12}
        if "/git/ref/tags/" in path:
            return {"ref":"refs/tags/"+TARGET["tag"],"object":{"type":"commit","sha":SHA}}
        if "/actions/runs/" in path:
            return {"id":12,"workflow_id":9,"head_sha":SHA,"event":"workflow_dispatch",
                    "repository":{"id":8},"status":"completed","conclusion":"success"}
        return {"id":9,"path":TARGET["workflow_path"],"state":"active"}
    monkeypatch.setattr(execution,"_request",request)
    assert execution.dispatch(RECORD,target,command)==12
    assert calls[-1]==("POST",root+"/actions/workflows/9/dispatches",
                      {"ref":TARGET["tag"],"inputs":{"wilsy_command_id":command,"expected_sha":SHA}})
    observed=execution.observe(RECORD,target,12)
    assert observed["conclusion"]=="success" and observed["production_certified"] is False
    assert token_calls==[True,False]


@pytest.mark.parametrize("operation",["DEPLOY","ROLLBACK"])
def test_release_dispatch_requires_fresh_environment_review_and_exact_tag(monkeypatch,operation):
    target=enroll(monkeypatch,[{**TARGET,"operation":operation,"environment":"staging",
                                "artifact_digest":"sha256:"+"a"*64}])[0]
    root="/repos/acme/plant"
    calls=[]
    protected=True
    monkeypatch.setattr(execution,"_token",lambda *a,**k:("synthetic-token",root,8))
    def request(client,method,path,token,deadline,payload=None):
        calls.append((method,path,payload))
        if path.endswith("/dispatches"):
            return {"workflow_run_id":12}
        if "/git/ref/tags/" in path:
            return {"ref":"refs/tags/"+TARGET["tag"],"object":{"type":"commit","sha":SHA}}
        if path.endswith("/deployment-branch-policies?per_page=100"):
            return {"total_count":1,"branch_policies":[{"type":"tag","name":TARGET["tag"]}]}
        if path.endswith("/environments/staging"):
            return {"name":"staging","deployment_branch_policy":{"protected_branches":False,"custom_branch_policies":True},
                    "protection_rules":[{"type":"required_reviewers","prevent_self_review":protected,"reviewers":[{"type":"User","reviewer":{"id":1}}]}]}
        return {"id":9,"path":TARGET["workflow_path"],"state":"active"}
    monkeypatch.setattr(execution,"_request",request)
    assert execution.dispatch(RECORD,target,"ewc-"+"e"*64)==12
    assert calls[-1][2]["inputs"]["artifact_digest"]==target["artifact_digest"]
    assert calls[-1][2]["inputs"]["environment"]=="staging"
    protected=False
    calls.clear()
    with pytest.raises(HTTPException,match="ENGINEERING_EXECUTION_ENVIRONMENT_PROTECTION_REQUIRED"):
        execution.dispatch(RECORD,target,"ewc-"+"e"*64)
    assert all(method=="GET" for method,_,_ in calls)


def test_changed_tag_prevents_dispatch(monkeypatch):
    target=enroll(monkeypatch)[0]
    monkeypatch.setattr(execution,"_token",lambda *a,**k:("synthetic-token","/repos/acme/plant",8))
    def request(client,method,path,token,deadline,payload=None):
        assert method=="GET"
        if "/git/ref/" in path:
            return {"ref":"refs/tags/"+TARGET["tag"],"object":{"type":"commit","sha":"f"*40}}
        return {"id":9,"path":TARGET["workflow_path"],"state":"active"}
    monkeypatch.setattr(execution,"_request",request)
    with pytest.raises(HTTPException,match="ENGINEERING_EXECUTION_REF_UNVERIFIED"):
        execution.dispatch(RECORD,target,"ewc-"+"e"*64)


def test_one_approval_claim_and_uncertain_outcome_are_never_redispatched(monkeypatch):
    target=enroll(monkeypatch)[0]
    store=Collection()
    kwargs={"tenant":TENANT,"project":PROJECT,"actor":"OWNER-A","approval_id":APPROVAL,
            "approval_fingerprint":"a"*128,"task_id":"ptk-"+"f"*48,"target":target,"session":SESSION}
    first,claimed=execution.claim(store,**kwargs)
    assert claimed and first["state"]=="DISPATCH_CLAIMED"
    again,claimed=execution.claim(store,**kwargs)
    assert not claimed and again==first
    uncertain=execution.finish(store,tenant=TENANT,project=PROJECT,command_id=first["command_id"],run_id=None,session=SESSION)
    assert uncertain["state"]=="DISPATCH_UNCERTAIN"
    again,claimed=execution.claim(store,**kwargs)
    assert not claimed and again==uncertain
    with pytest.raises(HTTPException,match="ENGINEERING_EXECUTION_CLAIM_TERMINAL"):
        execution.finish(store,tenant=TENANT,project=PROJECT,command_id=first["command_id"],run_id=12,session=SESSION)
    with pytest.raises(HTTPException,match="ENGINEERING_EXECUTION_COMMAND_NOT_FOUND"):
        execution.read_command(store,tenant="TENANT-B",project=PROJECT,command_id=first["command_id"],session=SESSION)


# ARTIFACT: tests/unit/test_engineering_github_workflow_execution.py
# VERSION: v1.2.0-PROVIDER-RELEASE-PROTECTION-CERT
# AUTHORITY BOUNDARY: Synthetic mocks only.
# TENANT POSTURE: Exact synthetic tenant/project.
# FAIL-CLOSED POSTURE: Changed target, cross-tenant and reused approval denied.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
