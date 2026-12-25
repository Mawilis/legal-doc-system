"""Explicitly enrolled GitHub workflow execution and durable admission.
TITLE: WILSY OS Governed Engineering Workflow Execution
VERSION: v1.3.0-PROVIDER-RELEASE-PROTECTION
AUTHORITY: Current EOS Projects approval and independently provisioned provider binding.
EPITOME: Pin exact workflow, tag, commit, operation and artifact; claim one dispatch per approval.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/engineering/github_workflow_execution.py
COLLABORATION / OWNERSHIP: EOS Engineering, Projects and tenant GitHub App enrollment.
CERTIFICATION / UPDATE DATE: 2026-12-14
CHANGELOG: v1.3.0-PROVIDER-RELEASE-PROTECTION requires fresh provider environment reviewer, no-self-review and exact tag policy evidence before release or rollback dispatch.
HISTORICAL CHANGELOG: v1.2.0-EXACT-HOSTED-SCENARIO pins named scenario inputs within the approved target fingerprint and dispatches only the enrolled scenario.
HISTORICAL CHANGELOG: v1.1.0-EXECUTION-HISTORY adds scoped durable history and verifies lightweight tag object identity without relying on provider URL formatting.
HISTORICAL CHANGELOG: v1.0.0-EXACT-WORKFLOW-ADMISSION introduces bounded hosted dispatch, durable single-use claims and separate run observation.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No arbitrary commands, redirects, user tokens or raw provider responses.
TENANT BOUNDARY: Exact tenant/project/repository revision and immutable provider identity.
AUTHORITY BOUNDARY: Workflow success is not deployment health, rollback success or production certification.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively; external runner cost authority must be enrolled independently.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import os
import re
import time
from typing import Any

import httpx
import jwt
from fastapi import HTTPException
from pymongo.errors import DuplicateKeyError

from tools.eos.engineering import github_repository_provider as github

SCHEMA = "WILSY-ENGINEERING-WORKFLOW-COMMAND/V1"
OPERATIONS = ("CI", "DEPLOY", "ROLLBACK", "SCENARIO")
SHA = re.compile(r"[a-f0-9]{40}")
ARTIFACT = re.compile(r"sha256:[a-f0-9]{64}")
TAG = re.compile(r"wilsy-execution-[a-f0-9]{40}")
IDENTITY = re.compile(r"ewc-[a-f0-9]{64}")
PERMISSIONS = {**github._PERMISSIONS, "actions":"write"}


def digest(value: Any) -> str:
    return hashlib.sha3_512(json.dumps(value,sort_keys=True,separators=(",",":"),
                                       ensure_ascii=True).encode()).hexdigest()


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _error(code: str, status: int = 409) -> HTTPException:
    return HTTPException(status, code)


def targets(record: dict[str, Any]) -> list[dict[str, Any]]:
    """Only explicitly enrolled, budget-authorized workflow definitions are executable.

    Provisioning is outside tenant CRUD. Tags must be independently protected
    against update/delete by the repository operator, and workflow source must
    enforce expected SHA, environment protection and artifact verification.
    This adapter never provisions hosted runners or bypasses protection rules.
    """
    binding = github.resolve_binding(record)
    raw = os.environ.get("WILSY_ENGINEERING_GITHUB_EXECUTION_BINDINGS", "")
    if not raw:
        return []
    try:
        rows = json.loads(raw)
        if not isinstance(rows,list) or len(rows)>500:
            raise ValueError
        fields = {"tenant_id","project_id","record_id","revision","repository_id","operation",
                  "workflow_id","workflow_path","tag","head_sha","environment","artifact_digest",
                  "hosted_execution_authorized","protected_ref_certified","scenario"}
        selected = []
        seen = set()
        for row in rows:
            if not isinstance(row,dict) or set(row)!=fields:
                raise ValueError
            if (row["operation"] not in OPERATIONS or not github._positive(row["workflow_id"])
                or not github._positive(row["repository_id"]) or not github._positive(row["revision"])
                or not all(isinstance(row[k],str) and row[k] for k in ("tenant_id","project_id","record_id"))
                or not isinstance(row["workflow_path"],str)
                or not re.fullmatch(r"\.github/workflows/[A-Za-z0-9_.-]+\.ya?ml",row["workflow_path"])
                or not isinstance(row["head_sha"],str) or not SHA.fullmatch(row["head_sha"])
                or not isinstance(row["tag"],str) or not TAG.fullmatch(row["tag"])
                or row["tag"]!="wilsy-execution-"+row["head_sha"]
                or row["hosted_execution_authorized"] is not True or row["protected_ref_certified"] is not True):
                raise ValueError
            if row["operation"]=="SCENARIO":
                if not isinstance(row["scenario"],str) or not re.fullmatch(r"[a-z][a-z0-9-]{0,79}",row["scenario"]):
                    raise ValueError
            elif row["scenario"] is not None:
                raise ValueError
            if row["operation"] in ("DEPLOY","ROLLBACK"):
                if (not isinstance(row["environment"],str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,80}",row["environment"])
                    or not isinstance(row["artifact_digest"],str) or not ARTIFACT.fullmatch(row["artifact_digest"])):
                    raise ValueError
            elif row["environment"] is not None or row["artifact_digest"] is not None:
                raise ValueError
            if all(row[k]==binding[k] for k in ("tenant_id","project_id","record_id","revision","repository_id")):
                fingerprint=digest(row)
                if fingerprint in seen:
                    raise ValueError
                seen.add(fingerprint)
                selected.append({**row,"target_fingerprint":fingerprint})
        return selected
    except (ValueError,TypeError,KeyError) as error:
        raise _error("ENGINEERING_EXECUTION_BINDINGS_INVALID",503) from error


def select_target(record: dict[str,Any], fingerprint: str) -> dict[str,Any]:
    for target in targets(record):
        if target["target_fingerprint"]==fingerprint:
            return target
    raise _error("ENGINEERING_EXECUTION_TARGET_NOT_ENROLLED",403)


def approval_rationale(target: dict[str,Any], task_fingerprint: str) -> str:
    """Bind independent approval to immutable execution target and current task revision."""
    return "ENGINEERING_EXECUTION "+digest([target["target_fingerprint"],task_fingerprint])


def _request(client: httpx.Client, method: str, path: str, token: str,
             deadline: float, payload: dict[str,Any] | None=None) -> Any:
    if time.monotonic()>=deadline:
        raise _error("ENGINEERING_EXECUTION_PROVIDER_DEADLINE",503)
    headers={"Authorization":"Bearer "+token,"Accept":"application/vnd.github+json",
             "X-GitHub-Api-Version":"2026-03-10","User-Agent":"Wilsy-Engineering"}
    try:
        with client.stream(method,github._HOST+path,headers=headers,json=payload) as response:
            if response.status_code not in (200,201):
                raise _error("ENGINEERING_EXECUTION_PROVIDER_UNCONFIRMED",503)
            body=bytearray()
            for chunk in response.iter_bytes():
                if len(body)+len(chunk)>github._MAX_BYTES or time.monotonic()>=deadline:
                    raise _error("ENGINEERING_EXECUTION_PROVIDER_UNCONFIRMED",503)
                body.extend(chunk)
            return json.loads(body)
    except (httpx.HTTPError,ValueError) as error:
        raise _error("ENGINEERING_EXECUTION_PROVIDER_UNCONFIRMED",503) from error


def _token(client: httpx.Client, record: dict[str,Any], deadline: float, *, write: bool) -> tuple[str,str,int]:
    binding=github.resolve_binding(record)
    # Separate execution App credentials, never elevate the observation App.
    prefix="WILSY_ENGINEERING_EXECUTION_GITHUB_APP_" if write else "WILSY_ENGINEERING_GITHUB_APP_"
    app_id=os.environ.get(prefix+"ID","")
    private_key=os.environ.get(prefix+"PRIVATE_KEY","")
    if not app_id.isdigit() or not private_key:
        raise _error("ENGINEERING_EXECUTION_APP_ENROLLMENT_REQUIRED",503)
    try:
        now=int(time.time())
        app_token=jwt.encode({"iat":now-60,"exp":now+480,"iss":app_id},private_key,algorithm="RS256")
    except (ValueError,TypeError,jwt.PyJWTError) as error:
        raise _error("ENGINEERING_EXECUTION_APP_KEY_INVALID",503) from error
    permissions=PERMISSIONS if write else github._PERMISSIONS
    # The execution App must be installed at the separately provisioned ID.
    installation=binding["installation_id"]
    if write:
        raw=os.environ.get("WILSY_ENGINEERING_EXECUTION_INSTALLATIONS","")
        try:
            mapping=json.loads(raw)
            key=str(binding["repository_id"])
            if not isinstance(mapping,dict) or not github._positive(mapping.get(key)):
                raise ValueError
            installation=mapping[key]
        except (ValueError,TypeError,KeyError) as error:
            raise _error("ENGINEERING_EXECUTION_APP_ENROLLMENT_REQUIRED",503) from error
    credentials=_request(client,"POST","/app/installations/"+str(installation)+"/access_tokens",
                         app_token,deadline,{"repository_ids":[binding["repository_id"]],"permissions":permissions})
    if (not isinstance(credentials,dict) or not isinstance(credentials.get("token"),str)
        or not credentials["token"] or credentials.get("permissions")!=permissions):
        raise _error("ENGINEERING_EXECUTION_TOKEN_SCOPE_INVALID",503)
    token=credentials["token"]
    root="/repos/"+binding["repository"]
    repo=_request(client,"GET",root,token,deadline)
    if not isinstance(repo,dict) or repo.get("id")!=binding["repository_id"] or repo.get("full_name")!=binding["repository"] or repo.get("archived") is not False:
        raise _error("ENGINEERING_EXECUTION_REPOSITORY_UNVERIFIED",503)
    return token,root,binding["repository_id"]


def _require_release_protection(client: httpx.Client, root: str, token: str,
                                deadline: float, target: dict[str,Any]) -> None:
    """Read current GitHub environment and exact tag policy; never modify or bypass them."""
    path=root+"/environments/"+target["environment"]
    env=_request(client,"GET",path,token,deadline)
    if not isinstance(env,dict) or env.get("name")!=target["environment"]:
        raise _error("ENGINEERING_EXECUTION_ENVIRONMENT_UNVERIFIED")
    rules=env.get("protection_rules")
    policy=env.get("deployment_branch_policy")
    if (not isinstance(rules,list) or not isinstance(policy,dict)
        or policy.get("custom_branch_policies") is not True
        or policy.get("protected_branches") is not False
        or not any(isinstance(rule,dict) and rule.get("type")=="required_reviewers"
                   and rule.get("prevent_self_review") is True
                   and isinstance(rule.get("reviewers"),list) and bool(rule["reviewers"])
                   for rule in rules)):
        raise _error("ENGINEERING_EXECUTION_ENVIRONMENT_PROTECTION_REQUIRED")
    policies=_request(client,"GET",path+"/deployment-branch-policies?per_page=100",token,deadline)
    if not isinstance(policies,dict) or not isinstance(policies.get("branch_policies"),list):
        raise _error("ENGINEERING_EXECUTION_ENVIRONMENT_TAG_POLICY_REQUIRED")
    entries=policies["branch_policies"]
    if (type(policies.get("total_count")) is not int or policies["total_count"]!=len(entries)
        or not any(isinstance(rule,dict) and rule.get("type")=="tag" and rule.get("name")==target["tag"]
                   for rule in entries)):
        raise _error("ENGINEERING_EXECUTION_ENVIRONMENT_TAG_POLICY_REQUIRED")


def dispatch(record: dict[str,Any], target: dict[str,Any], command_id: str) -> int:
    """Dispatch once after durable claim. Any uncertain response must not be retried."""
    if not IDENTITY.fullmatch(command_id) or select_target(record,target["target_fingerprint"])!=target:
        raise _error("ENGINEERING_EXECUTION_TARGET_CHANGED")
    deadline=time.monotonic()+30
    with httpx.Client(timeout=httpx.Timeout(5.0),follow_redirects=False,trust_env=False) as client:
        token,root,_=_token(client,record,deadline,write=True)
        workflow=_request(client,"GET",root+"/actions/workflows/"+str(target["workflow_id"]),token,deadline)
        if not isinstance(workflow,dict) or workflow.get("id")!=target["workflow_id"] or workflow.get("path")!=target["workflow_path"] or workflow.get("state")!="active":
            raise _error("ENGINEERING_EXECUTION_WORKFLOW_UNVERIFIED")
        tag=_request(client,"GET",root+"/git/ref/tags/"+target["tag"],token,deadline)
        if (not isinstance(tag,dict) or tag.get("ref")!="refs/tags/"+target["tag"]
            or not isinstance(tag.get("object"),dict) or tag["object"].get("type")!="commit"
            or tag["object"].get("sha")!=target["head_sha"]):
            raise _error("ENGINEERING_EXECUTION_REF_UNVERIFIED")
        inputs={"wilsy_command_id":command_id,"expected_sha":target["head_sha"]}
        if target["operation"]=="SCENARIO":
            inputs["scenario"]=target["scenario"]
        if target["operation"] in ("DEPLOY","ROLLBACK"):
            _require_release_protection(client,root,token,deadline,target)
            inputs.update({"environment":target["environment"],"artifact_digest":target["artifact_digest"]})
        response=_request(client,"POST",root+"/actions/workflows/"+str(target["workflow_id"])+"/dispatches",
                          token,deadline,{"ref":target["tag"],"inputs":inputs})
        if not isinstance(response,dict) or not github._positive(response.get("workflow_run_id")):
            raise _error("ENGINEERING_EXECUTION_DISPATCH_UNCONFIRMED",503)
        return response["workflow_run_id"]


def observe(record: dict[str,Any], target: dict[str,Any], run_id: int) -> dict[str,Any]:
    """Fresh exact provider run read; never asserts deployed service health."""
    if not github._positive(run_id):
        raise _error("ENGINEERING_EXECUTION_RUN_INVALID")
    if select_target(record,target["target_fingerprint"])!=target:
        raise _error("ENGINEERING_EXECUTION_TARGET_CHANGED")
    deadline=time.monotonic()+20
    with httpx.Client(timeout=httpx.Timeout(5.0),follow_redirects=False,trust_env=False) as client:
        token,root,repo_id=_token(client,record,deadline,write=False)
        row=_request(client,"GET",root+"/actions/runs/"+str(run_id),token,deadline)
        if (not isinstance(row,dict) or row.get("id")!=run_id or row.get("workflow_id")!=target["workflow_id"]
            or row.get("head_sha")!=target["head_sha"] or row.get("event")!="workflow_dispatch"
            or not isinstance(row.get("repository"),dict) or row["repository"].get("id")!=repo_id):
            raise _error("ENGINEERING_EXECUTION_RUN_SOURCE_MISMATCH")
        return {"run_id":run_id,"head_sha":target["head_sha"],"status":github._string(row.get("status")),
                "conclusion":None if row.get("conclusion") is None else github._string(row["conclusion"]),
                "observed_at":_now(),"production_certified":False}


def _query(tenant: str,project: str,command_id: str) -> dict[str,Any]:
    return {"_id":command_id,"tenant_id":tenant,"project_id":project,"doc_kind":"WORKFLOW_COMMAND"}


def read_command(collection: Any,*,tenant: str,project: str,command_id: str,session: Any) -> dict[str,Any]:
    if not IDENTITY.fullmatch(command_id):
        raise _error("ENGINEERING_EXECUTION_COMMAND_INVALID",422)
    row=collection.find_one(_query(tenant,project,command_id),session=session)
    if row is None:
        raise _error("ENGINEERING_EXECUTION_COMMAND_NOT_FOUND",404)
    value=row.get("record")
    if (not isinstance(value,dict) or value.get("schema")!=SCHEMA or value.get("command_id")!=command_id
        or value.get("tenant_id")!=tenant or value.get("project_id")!=project
        or value.get("fingerprint")!=digest({k:v for k,v in value.items() if k!="fingerprint"})):
        raise _error("ENGINEERING_EXECUTION_COMMAND_UNVERIFIED",503)
    return value


def list_commands(collection: Any,*,tenant: str,project: str,record_id: str,session: Any) -> list[dict[str,Any]]:
    rows=collection.find({"tenant_id":tenant,"project_id":project,"doc_kind":"WORKFLOW_COMMAND",
                          "record.target.record_id":record_id},session=session).sort("record.created_at",-1).limit(20)
    return [read_command(collection,tenant=tenant,project=project,command_id=row["_id"],session=session)
            for row in rows]


def claim(collection: Any,*,tenant: str,project: str,actor: str,approval_id: str,
          approval_fingerprint: str,task_id: str,target: dict[str,Any],session: Any) -> tuple[dict[str,Any],bool]:
    """One durable dispatch claim per approval, irrespective of client retry key."""
    command_id="ewc-"+digest([tenant,project,approval_id])[:64]
    query=_query(tenant,project,command_id)
    if collection.find_one(query,session=session) is not None:
        original=read_command(collection,tenant=tenant,project=project,command_id=command_id,session=session)
        if original["target"]!=target or original["approval_fingerprint"]!=approval_fingerprint or original["task_id"]!=task_id:
            raise _error("ENGINEERING_EXECUTION_APPROVAL_ALREADY_USED")
        return original,False
    value={"schema":SCHEMA,"tenant_id":tenant,"project_id":project,"command_id":command_id,
           "actor_principal_id":actor,"approval_id":approval_id,"approval_fingerprint":approval_fingerprint,
           "task_id":task_id,"target":target,"state":"DISPATCH_CLAIMED","run_id":None,"created_at":_now(),
           "updated_at":_now(),"production_certified":False}
    value["fingerprint"]=digest(value)
    try:
        collection.insert_one({**query,"record":value},session=session)
    except DuplicateKeyError as error:
        raise _error("ENGINEERING_EXECUTION_CONCURRENT_CLAIM") from error
    return value,True


def finish(collection: Any,*,tenant: str,project: str,command_id: str,run_id: int | None,session: Any) -> dict[str,Any]:
    original=read_command(collection,tenant=tenant,project=project,command_id=command_id,session=session)
    if original["state"]!="DISPATCH_CLAIMED":
        raise _error("ENGINEERING_EXECUTION_CLAIM_TERMINAL")
    if run_id is not None and not github._positive(run_id):
        raise _error("ENGINEERING_EXECUTION_RUN_INVALID")
    value={**{k:v for k,v in original.items() if k!="fingerprint"},"state":"RUN_IDENTIFIED" if run_id is not None else "DISPATCH_UNCERTAIN",
           "run_id":run_id,"updated_at":_now()}
    value["fingerprint"]=digest(value)
    query=_query(tenant,project,command_id)
    if collection.replace_one({**query,"record.fingerprint":original["fingerprint"]},{**query,"record":value},session=session).matched_count!=1:
        raise _error("ENGINEERING_EXECUTION_CONCURRENT_REVISION")
    return value


# ARTIFACT: tools/eos/engineering/github_workflow_execution.py
# VERSION: v1.3.0-PROVIDER-RELEASE-PROTECTION
# AUTHORITY BOUNDARY: Exact independent approval and separately enrolled execution App.
# TENANT POSTURE: Exact project, tenant, repository and immutable target.
# FAIL-CLOSED POSTURE: Unknown dispatch never automatically repeated; provider success never implies production health.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
