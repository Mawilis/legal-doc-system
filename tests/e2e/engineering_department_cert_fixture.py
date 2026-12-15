"""TITLE: WILSY OS Disposable Engineering Department Browser Fixture
VERSION: v1.2.0-DISPOSABLE-CANDIDATE-ISSUER
CHANGELOG: v1.2.0-DISPOSABLE-CANDIDATE-ISSUER Signs an exact synthetic subject in an admitted disposable database.
AUTHORITY: Explicit synthetic fixture IAM; authenticated EOS owns all department/project commands.
EPITOME: Prepare a paying tenant with explicitly designated departments before read-only browser acceptance.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/e2e/engineering_department_cert_fixture.py
COLLABORATION / OWNERSHIP: Existing browser fixture, canonical Projects HTTP, department audit and Engineering browser tests.
CERTIFICATION / UPDATE DATE: 2026-12-15
HISTORICAL CHANGELOG: v1.1.0-EMPLOYEE-AND-HIRING-EXECUTION-FIXTURE adds independently authenticated employee contributor/workforce facts, exact authorized task mutation boundaries and real synthetic hiring commands.
HISTORICAL CHANGELOG: v1.0.0-EMPLOYEE-AND-HIRING-EXECUTION-FIXTURE adds bounded synthetic IAM/product preparation, actual HTTP setup commands, and no-write source fingerprints.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: No response bodies, bearer tokens or credentials printed.
TENANT BOUNDARY: UUID-owned synthetic database only; durable HR, Founder tenant and canonical ports denied.
AUTHORITY BOUNDARY: Test IAM preparation grants no real user authority; actual HTTP commands independently authorize.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
import base64
import hashlib
import json
import os
import re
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
from tools.eos.kernel import db as kernel_db
from browser_cert_fixture import (AuthRegistry, PrincipalAuthority, PrincipalStatus, PrincipalAuthorityRepository,
    TenantMembershipAuthority, TenantMembershipStatus, TenantMembershipRepository,
    TenantBusinessRoleAuthority, TenantBusinessRoleStatus, TenantBusinessRoleRepository,
    _approved_documents, LegalAgreementType, AcceptanceMethod, LegalAcceptanceEvidence, LegalAcceptanceRegistry,
    WorkforceRelationship, WorkforceRelationshipStatus, WorkforceRelationshipType, WorkforceScopeKind, workforce_relationship_registry)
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


def _fingerprint(database: Any, tenant: str, mutable_task: str | None = None) -> str:
    """Hash exact tenant source data without exposing business records in evidence."""
    values = {}
    for name in COLLECTIONS:
        values[name] = sorted(json_util.dumps(row, sort_keys=True, separators=(",", ":"))
                              for row in database[name].find({"tenant_id": tenant}) if not (mutable_task and name in {projects.PROJECT_TASK_COLLECTION, projects.PROJECT_TASK_EVENT_COLLECTION} and row.get("task_id") == mutable_task))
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
        connected, _ = kernel_db.connect_db(force_reconnect=True)
        if not connected or kernel_db.get_database() is None:
            raise RuntimeError("ENGINEERING_EMPLOYEE_DATABASE_UNAVAILABLE")
        auth = AuthRegistry()
        employee_users = {}
        for key in ("engineering_employee", "engineering_peer"):
            user = auth.register_user(email=key+"-"+uuid4().hex+"@example.com", password="Synthetic-"+uuid4().hex+"!",
                firstName="Synthetic",lastName="Engineer",role="PROJECTS_PARTICIPANT_CONTRIBUTOR",tenantId=state["tenant_id"])
            database["users"].update_one({"user_id":user.id},{"$set":{"mfaRegistered":True}})
            employee_users[key]=user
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
            for key,user in employee_users.items():
                PrincipalAuthorityRepository.create(PrincipalAuthority(user.id,PrincipalStatus.ACTIVE,0),database["principal_authorities"],session=session)
                TenantMembershipRepository.insert(TenantMembershipAuthority(user.id,tenant,TenantMembershipStatus.ACTIVE,0),database["tenant_memberships"],session=session)
                TenantBusinessRoleRepository.insert(TenantBusinessRoleAuthority(user.id,tenant,"tenant_employee",TenantBusinessRoleStatus.ACTIVE,0,now,None),database["tenant_business_roles"],session=session)
                RoleAssignmentRepository.insert(RoleAssignmentAuthority(user.id,tenant,"PROJECTS_PARTICIPANT_CONTRIBUTOR",RoleAssignmentStatus.ACTIVE,0),database["role_assignments"],session=session)
                for document in _approved_documents(now):
                    if document.agreement_type is LegalAgreementType.ADMIN_RESPONSIBILITY_NOTICE:
                        continue
                    method=AcceptanceMethod.ACKNOWLEDGEMENT if document.agreement_type is LegalAgreementType.INSTITUTIONAL_CHARTER else AcceptanceMethod.ACCEPTANCE
                    fingerprint=LegalAcceptanceEvidence.fingerprint_payload(tenant_id=tenant,principal_id=user.id,agreement_type=document.agreement_type,
                        document_id=document.document_id,document_version=document.version,document_sha3_512=document.sha3_512,acceptance_method=method,locale="en-ZA")
                    acceptance=LegalAcceptanceEvidence(acceptance_id="BROWSER-EMPLOYEE-ACCEPT-"+uuid4().hex,tenant_id=tenant,principal_id=user.id,
                        agreement_type=document.agreement_type,document_id=document.document_id,document_version=document.version,document_sha3_512=document.sha3_512,
                        accepted_at=now,acceptance_method=method,actor_role_at_acceptance="tenant_employee",session_id="browser-cert:"+user.id,
                        locale="en-ZA",authority_representation="authenticated_user_acknowledgement_only",evidence_fingerprint=fingerprint,
                        idempotency_key="employee-cert:"+user.id+":"+document.document_id)
                    LegalAcceptanceRegistry.create_or_replay(acceptance,database["legal_acceptance_evidence"],idempotency_key=acceptance.idempotency_key,session=session)
                workforce_relationship_registry.persist_revision(WorkforceRelationship(relationship_id="engineering-"+uuid4().hex,revision=1,
                    scope_kind=WorkforceScopeKind.TENANT,scope_id=tenant,principal_id=user.id,relationship_type=WorkforceRelationshipType.EMPLOYEE,
                    status=WorkforceRelationshipStatus.ACTIVE,effective_from=now,effective_until=None,status_effective_at=now,
                    reason_reference="synthetic-engineering-productivity-cert",supersedes_fingerprint=None),
                    collection=database[workforce_relationship_registry.COLLECTION_NAME],session=session)
            products.create_or_replay(entitlement, database[products.HISTORY_COLLECTION], database[products.CURRENT_COLLECTION], session=session)
            products.transition(tenant_id=tenant, entitlement_id=eid, target_state="ACTIVE", expected_revision=0,
                evidence_reference="synthetic-engineering-browser-active", evidence_fingerprint="e" * 128, occurred_at=now,
                history_collection=database[products.HISTORY_COLLECTION], current_collection=database[products.CURRENT_COLLECTION], session=session)
        with client.start_session() as session:
            session.with_transaction(write, read_concern=ReadConcern("snapshot"), write_concern=WriteConcern("majority",j=True))
        for key,user in employee_users.items():
            current=auth.get_user_by_id(user.id)
            if current is None:raise RuntimeError("ENGINEERING_EMPLOYEE_AUTH_READBACK_MISSING")
            state["actors"][key]={"principal_id":user.id,"business_role":"tenant_employee","access_token":auth.create_session(current).token}
    state_path.write_text(json.dumps(state));state_path.chmod(0o600)
    print("ENGINEERING_SYNTHETIC_PROJECTS_AUTHORITY_PREPARED")


def _signed_subject(database, tenant, candidate, profile):
    """Simulate the external issuer only. Discard its signing key before browser use."""
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
    from tools.eos.saas.hr.candidate_enrollment_identity_attestation import candidate_subject_binding
    from tools.eos.workforce.service.identity_issuer_accreditation_currentness import ACCREDITATIONS
    key = Ed25519PrivateKey.generate()
    public = key.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
    now = datetime.now(timezone.utc)
    issuer = {"tenant_id":tenant,"issuer_id":"synthetic-issuer","trust_key_id":"cert-"+uuid4().hex}
    accreditation = {"tenant_id":tenant,"issuer_id":issuer["issuer_id"],
        "public_key_sha3_512":hashlib.sha3_512(public).hexdigest(),
        "accreditation_reference":"synthetic-"+uuid4().hex,"expires_at":now+timedelta(days=20)}
    database[ACCREDITATIONS].insert_one({**accreditation,"verified_by":"synthetic-accreditor","status":"VERIFIED"})
    database["hr_employee_identity_issuer_trust"].insert_one({**accreditation,**issuer,
        "public_key_base64":base64.b64encode(public).decode(),"status":"APPROVED",
        "created_by":"synthetic-trust-maker","approved_by":"synthetic-trust-checker",
        "external_verified_by":"synthetic-accreditor","approved_at":now-timedelta(hours=1),
        "effective_from":now-timedelta(days=1)})
    claim = {**issuer,"schema":"wilsy.hr.candidate_enrollment_identity_proof.v1",
        "candidate_id":candidate,"candidate_profile_reference":profile,
        "candidate_principal_id":"cert-"+tenant,"identity_proof_method":"GOVERNMENT_DOCUMENT_AND_LIVENESS",
        "identity_proof_reference":"synthetic-proof-"+uuid4().hex,
        "verified_at":(now-timedelta(minutes=1)).isoformat(),"expires_at":(now+timedelta(days=2)).isoformat(),
        "subject_binding_sha3_512":candidate_subject_binding(tenant_id=tenant,candidate_id=candidate,
            candidate_profile_reference=profile)}
    signature = key.sign(json.dumps(claim,sort_keys=True,separators=(",",":")).encode())
    return {"attestation":claim,"signature_base64":base64.b64encode(signature).decode()}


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
        project=command("POST","",{"name":"Synthetic employee delivery"})["project"]
        command("PATCH","/"+project["project_id"]+"/assignment",{"expected_revision":project["revision"],
            "owner_principal_id":actor["principal_id"],"department_id":evidence["departments"][0]})
        employee_tasks=[]
        for key,title in (("engineering_employee","Synthetic employee Engineering task"),("engineering_peer","Synthetic peer Engineering task")):
            person=state["actors"][key]["principal_id"]
            command("POST","/"+project["project_id"]+"/participants",{"principal_id":person,"role":"CONTRIBUTOR"})
            task=command("POST","/"+project["project_id"]+"/tasks",{"kind":"TASK","title":title,"description":"Explicit disposable employee execution certification.","assignee_principal_id":person})["task"]
            employee_tasks.append(task["task_id"])
        evidence["employee"]={"project_id":project["project_id"],"task_id":employee_tasks[0],"peer_task_id":employee_tasks[1]}
        read = http_client.get("/api/my-work")
        if read.status_code!=200:
            raise RuntimeError("ENGINEERING_FIXTURE_MY_WORK_READ_FAILED:"+str(read.status_code))
        rows=[row for row in read.json()["items"] if row["source"]=="PROJECTS"]
        if len(rows)!=3 or sum(row["project_department_evidence"]["workspace"]=="ENGINEERING" for row in rows)!=2:
            raise RuntimeError("ENGINEERING_FIXTURE_DEPARTMENT_PROJECTION_UNVERIFIED")
    # Source-authorized hiring setup is isolated from the restored company.
    # Approval is a separate Director identity, never inherited by the Manager.
    with httpx.Client(base_url=base_url,timeout=30) as hiring:
        def hire(role: str, method: str, path: str, body: dict[str,Any]) -> dict[str,Any]:
            response=hiring.request(method,"/api/hr/"+path,json=body,headers={
                "Authorization":"Bearer "+state["actors"][role]["access_token"],"X-Tenant-ID":state["tenant_id"],"Idempotency-Key":"hiring-browser-"+uuid4().hex})
            if response.status_code not in {200,201}:
                detail=response.json().get("detail")
                code=detail if isinstance(detail,str) and re.fullmatch(r"[A-Z][A-Z0-9_]{0,119}",detail) else "DETAIL_OMITTED"
                raise RuntimeError("ENGINEERING_HIRING_SOURCE_FAILED:"+str(response.status_code)+":"+code)
            return response.json()
        requisition=hire("hr_manager","POST","headcount-requisitions",{"department_id":evidence["departments"][0],"position_title":"Synthetic Talent Acquisition Specialist",
            "employment_type":"FULL_TIME","work_location":"Remote","headcount":1,"business_justification":"Disposable real browser custody and geometry certificate"})
        rid=requisition["requisition_id"]
        hire("hr_manager","POST","headcount-requisitions/"+rid+"/submit",{"expected_revision":1})
        hire("hr_director","POST","headcount-requisitions/"+rid+"/decision",{"expected_revision":2,"decision":"APPROVE","reason":"Independent synthetic browser certificate"})
        evidence["hiring_candidates"]=[]
        for index in range(4):
            profile=hire("hr_manager","POST","hiring/profiles",{"requisition_id":rid,"legal_given_name":"Synthetic","legal_family_name":"Applicant","contact_email":"synthetic-"+str(index)+"@example.invalid"})
            candidate=hire("hr_manager","POST","hiring/candidates",{"candidate_id":"CND-BROWSER-"+uuid4().hex,"requisition_id":rid,
                "candidate_profile_reference":profile["profile_reference"],"source":"CAREERS_PORTAL"})
            evidence["hiring_candidates"].append(candidate["candidate_id"])
            if index == 0 and os.getenv("WILSY_CERT_INTERVIEW_ISSUER") == "1":
                with MongoClient(_uri(),serverSelectionTimeoutMS=5000,tz_aware=True) as client:
                    evidence["issuer_proof"] = _signed_subject(_owned_database(client), state["tenant_id"],
                        candidate["candidate_id"], profile["profile_reference"])
    with MongoClient(_uri(),serverSelectionTimeoutMS=5000,tz_aware=True) as client:
        evidence["read_only_sha3_512"]=_fingerprint(_owned_database(client),state["tenant_id"],evidence["employee"]["task_id"])
    state["engineering_departments"]=evidence
    state_path.write_text(json.dumps(state),encoding="utf-8")
    state_path.chmod(0o600)
    print("ENGINEERING_AUTHENTICATED_DEPARTMENT_CHAIN_VERIFIED")


def verify(state_path: Path) -> None:
    """Require identical canonical source content after the read-only browser journey."""
    state = _admit(state_path)
    with MongoClient(_uri(),serverSelectionTimeoutMS=5000,tz_aware=True) as client:
        database=_owned_database(client); employee=state["engineering_departments"]["employee"]
        if _fingerprint(database,state["tenant_id"],employee["task_id"])!=state["engineering_departments"]["read_only_sha3_512"]:
            raise RuntimeError("ENGINEERING_BROWSER_UNEXPECTED_SOURCE_MUTATION")
        task=database[projects.PROJECT_TASK_COLLECTION].find_one({"tenant_id":state["tenant_id"],"project_id":employee["project_id"],"task_id":employee["task_id"]})
        events=list(database[projects.PROJECT_TASK_EVENT_COLLECTION].find({"tenant_id":state["tenant_id"],"task_id":employee["task_id"]}).sort("revision",1))
        if (not task or task.get("status")!="DONE" or task.get("revision")!=3
            or task.get("assignee_principal_id")!=state["actors"]["engineering_employee"]["principal_id"] or len(events)!=3
            or [event.get("result_snapshot",{}).get("status") for event in events]!=["TODO","IN_PROGRESS","DONE"]):
            raise RuntimeError("ENGINEERING_EMPLOYEE_EXECUTION_AUDIT_UNVERIFIED")
    print("ENGINEERING_BROWSER_SOURCE_READ_ONLY_VERIFIED")


def cleanup(state_path: Path) -> None:
    """Drop only this runner-owned disposable DB; durable HR is always denied.

    This certificate explicitly creates disposable hiring data. The ordinary
    fixture's populated-practice guard remains intact for every other scope.
    """
    state=_admit(state_path)
    parent=state_path.parent
    if (not parent.name.startswith("wilsy-l8-8m-r3-") or parent.is_symlink()
        or parent.stat().st_uid!=os.getuid() or parent.stat().st_mode&0o077):
        raise RuntimeError("ENGINEERING_DISPOSABLE_CLEANUP_SCOPE_DENIED")
    with MongoClient(_uri(),serverSelectionTimeoutMS=5000) as client:
        database=_owned_database(client)
        if database.name!=state["database_name"]:
            raise RuntimeError("ENGINEERING_DISPOSABLE_CLEANUP_DATABASE_MISMATCH")
        client.drop_database(database.name)
    print("ENGINEERING_EXPLICIT_DISPOSABLE_DATABASE_REMOVED")


def main() -> None:
    """Admit only explicit prepare, authenticated seed and read-only verify phases."""
    parser=argparse.ArgumentParser()
    parser.add_argument("command",choices=("prepare","seed","verify","cleanup"))
    parser.add_argument("--state",type=Path,required=True)
    parser.add_argument("--base-url",default="")
    args=parser.parse_args()
    if args.command=="prepare":prepare(args.state)
    elif args.command=="seed":seed(args.state,args.base_url)
    elif args.command=="cleanup":cleanup(args.state)
    else:verify(args.state)


if __name__=="__main__":
    main()

# ARTIFACT: engineering_department_cert_fixture.py
# VERSION: v1.2.0-DISPOSABLE-CANDIDATE-ISSUER
# AUTHORITY BOUNDARY: Disposable synthetic setup only; actual commands authorize through EOS.
# TENANT POSTURE: Exact UUID fixture; durable and Founder targets denied.
# FAIL-CLOSED POSTURE: No command replay, wrong source or unexpected browser mutation.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
