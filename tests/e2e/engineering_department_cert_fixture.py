"""TITLE: WILSY OS Disposable Engineering Department Browser Fixture
VERSION: v1.0.0-AUTHENTICATED-DESIGNATION-FIXTURE
AUTHORITY: Explicit synthetic fixture IAM; authenticated EOS owns all department/project commands.
EPITOME: Prepare a paying tenant with explicitly designated departments before read-only browser acceptance.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/e2e/engineering_department_cert_fixture.py
COLLABORATION / OWNERSHIP: Existing browser fixture, canonical Projects HTTP, department audit and Engineering browser tests.
CERTIFICATION / UPDATE DATE: 2026-12-14
CHANGELOG: v1.0.0-AUTHENTICATED-DESIGNATION-FIXTURE adds bounded synthetic IAM/product preparation, actual HTTP setup commands, and no-write source fingerprints.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: No response bodies, bearer tokens or credentials printed.
TENANT BOUNDARY: UUID-owned synthetic database only; durable HR, Founder tenant and canonical ports denied.
AUTHORITY BOUNDARY: Test IAM preparation grants no real user authority; actual HTTP commands independently authorize.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit
from uuid import uuid4

from bson import json_util
import httpx
from pymongo import MongoClient
from pymongo.read_concern import ReadConcern
from pymongo.write_concern import WriteConcern

from browser_cert_fixture import _owned_database, _uri, RoleAssignmentAuthority, RoleAssignmentStatus, RoleAssignmentRepository
from tools.eos.api import projects_router as projects
from tools.eos.saas.domain.tenant_product_entitlement import create_tenant_product_entitlement
from tools.eos.saas.entitlement import tenant_product_entitlement_registry as products

COLLECTIONS = ("wilsy_tenant_departments", "wilsy_tenant_department_events", projects.PROJECT_COLLECTION,
               projects.PROJECT_EVENT_COLLECTION, projects.PROJECT_TASK_COLLECTION, projects.PROJECT_TASK_EVENT_COLLECTION,
               projects.PROJECT_PARTICIPANT_COLLECTION, projects.PROJECT_PARTICIPANT_EVENT_COLLECTION,
               "wilsy_project_work_purposes", "wilsy_project_work_purpose_events")


def _admit(state_path: Path) -> dict[str, Any]:
    """Reject durable/shared runtimes before any fixture preparation or command."""
    target = urlsplit(_uri())
    state = json.loads(state_path.read_text())
    if (os.getenv("WILSY_ENGINEERING_TEST_MODE") != "isolated"
        or os.getenv("WILSY_ENGINEERING_MANAGED_HR") == "1"
        or target.hostname != "127.0.0.1" or target.port in {27017,27021}
        or not str(state.get("database_name", "")).startswith("wilsy_l8_8m_r3_engineering_")
        or not str(state.get("tenant_id", "")).startswith("browser-tenant-")
        or state["tenant_id"] == projects.WILSY_COMPANY_TENANT_ID
        or state_path.is_symlink()):
        raise RuntimeError("ENGINEERING_DEPARTMENT_FIXTURE_SCOPE_DENIED")
    return state


def _fingerprint(database: Any, tenant: str) -> str:
    """Hash exact tenant source data without exposing business records in evidence."""
    values = {}
    for name in COLLECTIONS:
        values[name] = sorted(json_util.dumps(row, sort_keys=True, separators=(",", ":"))
                              for row in database[name].find({"tenant_id": tenant}))
    return hashlib.sha3_512(json.dumps(values, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def prepare(state_path: Path) -> None:
    """Issue synthetic source IAM/product prerequisites in the disposable fixture.

    This is explicit test setup through existing canonical registries, not a
    bypass in runtime authorization. Department/project business records are
    subsequently created through the authenticated HTTP source commands only.
    """
    state = _admit(state_path)
    with MongoClient(_uri(), serverSelectionTimeoutMS=5000, tz_aware=True) as client:
        database = _owned_database(client)
        if database.name != state["database_name"]:
            raise RuntimeError("ENGINEERING_DEPARTMENT_FIXTURE_DATABASE_MISMATCH")
        tenant, person = state["tenant_id"], state["actors"]["tenant_owner"]["principal_id"]
        now = datetime.now(timezone.utc)
        eid = projects.derive_tenant_product_entitlement_id(tenant, projects.TenantProductId.PROJECTS)
        entitlement = create_tenant_product_entitlement(tenant_id=tenant, entitlement_id=eid,
            product_id=projects.TenantProductId.PROJECTS, source_evidence_reference="synthetic-engineering-browser",
            source_evidence_fingerprint="d" * 128)
        def write(session: Any) -> None:
            for role in ("ENTERPRISE_ADMIN", "PROJECTS_TENANT_OWNER", "PROJECTS_PARTICIPANT_CONTRIBUTOR"):
                RoleAssignmentRepository.insert(RoleAssignmentAuthority(person, tenant, role, RoleAssignmentStatus.ACTIVE, 0),
                                                database["role_assignments"], session=session)
            products.create_or_replay(entitlement, database[products.HISTORY_COLLECTION], database[products.CURRENT_COLLECTION], session=session)
            products.transition(tenant_id=tenant, entitlement_id=eid, target_state="ACTIVE", expected_revision=0,
                evidence_reference="synthetic-engineering-browser-active", evidence_fingerprint="e" * 128, occurred_at=now,
                history_collection=database[products.HISTORY_COLLECTION], current_collection=database[products.CURRENT_COLLECTION], session=session)
        with client.start_session() as session:
            session.with_transaction(write, read_concern=ReadConcern("snapshot"), write_concern=WriteConcern("majority",j=True))
    print("ENGINEERING_SYNTHETIC_PROJECTS_AUTHORITY_PREPARED")


def seed(state_path: Path, base_url: str) -> None:
    """Run independently authorized department/designation/project commands.

    Each command has its own unique key and is submitted exactly once. No
    uncertain command is replayed; setup fails on a transport or source error.
    """
    state = _admit(state_path)
    target = urlsplit(base_url)
    if target.scheme != "http" or target.hostname != "127.0.0.1" or target.port in {None,9095,5173} or target.path or target.username:
        raise RuntimeError("ENGINEERING_DEPARTMENT_FIXTURE_EOS_TARGET_DENIED")
    actor = state["actors"]["tenant_owner"]
    headers = {"Authorization":"Bearer " + actor["access_token"], "X-Tenant-ID":state["tenant_id"]}
    evidence: dict[str, Any] = {"departments":[],"projects":[],"tasks":[]}
    with httpx.Client(base_url=base_url, headers=headers, timeout=30) as http_client:
        def command(method: str, path: str, body: dict[str, Any]) -> dict[str, Any]:
            response = http_client.request(method,"/api/projects"+path,json=body,headers={"Idempotency-Key":"engineering-browser-"+uuid4().hex})
            if response.status_code not in {200,201}:
                raise RuntimeError("ENGINEERING_FIXTURE_SOURCE_COMMAND_FAILED:"+str(response.status_code)+":"+(path.strip('/').split('/')[0] or 'root'))
            return response.json()
        for index,name in enumerate(("Systems engineering", "Platform engineering", "Customer operations")):
            department = command("POST","/departments",{"name":name})["department"]
            if index<2:
                command("POST","/departments/"+department["department_id"]+"/operating-workspaces/engineering",
                        {"expected_revision":department["revision"],"enabled":True})
            project = command("POST","",{"name":"Synthetic department work "+str(index+1)})["project"]
            command("PATCH","/"+project["project_id"]+"/assignment",{"expected_revision":project["revision"],
                    "owner_principal_id":actor["principal_id"],"department_id":department["department_id"]})
            command("POST","/"+project["project_id"]+"/participants",{"principal_id":actor["principal_id"],"role":"CONTRIBUTOR"})
            title=("Synthetic Engineering operating task","Synthetic Engineering platform task","Synthetic other department task")[index]
            task = command("POST","/"+project["project_id"]+"/tasks",{"kind":"TASK","title":title,
                "description":"Disposable authenticated Engineering department certification.","assignee_principal_id":actor["principal_id"]})["task"]
            if index==1:
                task=command("POST","/"+project["project_id"]+"/tasks/"+task["task_id"]+"/transition",{"expected_revision":task["revision"],"status":"BLOCKED"})["task"]
            command("POST","/"+project["project_id"]+"/tasks/"+task["task_id"]+"/work-purpose",
                {"audience":"OPERATING" if index==0 else "PLATFORM_BUILD","reason":"Explicit synthetic source purpose for independent department certification.",
                 "expected_task_revision":task["revision"],"expected_purpose_revision":0})
            evidence["departments"].append(department["department_id"])
            evidence["projects"].append(project["project_id"])
            evidence["tasks"].append(task["task_id"])
        read = http_client.get("/api/my-work")
        if read.status_code!=200:
            raise RuntimeError("ENGINEERING_FIXTURE_MY_WORK_READ_FAILED:"+str(read.status_code))
        rows=[row for row in read.json()["items"] if row["source"]=="PROJECTS"]
        if len(rows)!=3 or sum(row["project_department_evidence"]["workspace"]=="ENGINEERING" for row in rows)!=2:
            raise RuntimeError("ENGINEERING_FIXTURE_DEPARTMENT_PROJECTION_UNVERIFIED")
    with MongoClient(_uri(),serverSelectionTimeoutMS=5000,tz_aware=True) as client:
        evidence["read_only_sha3_512"]=_fingerprint(_owned_database(client),state["tenant_id"])
    state["engineering_departments"]=evidence
    state_path.write_text(json.dumps(state),encoding="utf-8")
    state_path.chmod(0o600)
    print("ENGINEERING_AUTHENTICATED_DEPARTMENT_CHAIN_VERIFIED")


def verify(state_path: Path) -> None:
    """Require identical canonical source content after the read-only browser journey."""
    state = _admit(state_path)
    with MongoClient(_uri(),serverSelectionTimeoutMS=5000,tz_aware=True) as client:
        if _fingerprint(_owned_database(client),state["tenant_id"])!=state["engineering_departments"]["read_only_sha3_512"]:
            raise RuntimeError("ENGINEERING_BROWSER_UNEXPECTED_SOURCE_MUTATION")
    print("ENGINEERING_BROWSER_SOURCE_READ_ONLY_VERIFIED")


def main() -> None:
    """Admit only explicit prepare, authenticated seed and read-only verify phases."""
    parser=argparse.ArgumentParser()
    parser.add_argument("command",choices=("prepare","seed","verify"))
    parser.add_argument("--state",type=Path,required=True)
    parser.add_argument("--base-url",default="")
    args=parser.parse_args()
    if args.command=="prepare":prepare(args.state)
    elif args.command=="seed":seed(args.state,args.base_url)
    else:verify(args.state)


if __name__=="__main__":
    main()

# ARTIFACT: engineering_department_cert_fixture.py
# VERSION: v1.0.0-AUTHENTICATED-DESIGNATION-FIXTURE
# AUTHORITY BOUNDARY: Disposable synthetic setup only; actual commands authorize through EOS.
# TENANT POSTURE: Exact UUID fixture; durable and Founder targets denied.
# FAIL-CLOSED POSTURE: No command replay, wrong source or unexpected browser mutation.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
