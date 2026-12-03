"""TITLE: WILSY OS P0 Agreement Work Emission Certification
VERSION: v1.0.0-P0-AGREEMENT-WORK-EMISSION-CERT
AUTHORITY: Synthetic tenant and exact HR maker source projections.
EPITOME: Verify eligible offer becomes executable My Work and disappears after source completion.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_p0_tenant_agreement_my_work_emission.py
COLLABORATION / OWNERSHIP: Tenant employment agreement router and unified My Work.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.0.0-P0-AGREEMENT-WORK-EMISSION-CERT covers current Finance, candidate selection, owner, and preparation suppression.
COMPLIANCE: AGENTS.md; POPIA section 19.
SECURITY / PRIVACY POSTURE: Synthetic opaque IDs; no applicant PII.
TENANT BOUNDARY: The projected source is exact tenant + principal.
AUTHORITY BOUNDARY: Source emits no command/permission or signed agreement.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from datetime import datetime,timedelta,timezone
from types import SimpleNamespace

import pytest
from tools.eos.api import tenant_employment_agreement_router as source

NOW=datetime(2026,12,3,18,tzinfo=timezone.utc)
TENANT="TENANT-ALPHA"
ACTOR="hr-maker"
OFFER="OFF-123456"


class Preparations:
    def __init__(self): self.present=False
    def find_one(self,query,session=None):
        assert query=={"tenant_id":TENANT,"offer_id":OFFER}
        return {"preparation_id":"EAP-EXISTS"} if self.present else None


class Registry:
    def __init__(self,offer):self.offer=offer
    def list_offers(self,*,tenant_id,limit,offset,session):
        assert tenant_id==TENANT
        return ([self.offer] if offset==0 else []),1


def test_work_only_for_actual_maker_approved_selected_and_finance(monkeypatch):
    prep=Preparations()
    offer=SimpleNamespace(
        tenant_id=TENANT,offer_id=OFFER,revision=4,
        status=SimpleNamespace(value="APPROVED"),
        terms=SimpleNamespace(expires_at=NOW+timedelta(days=2)),
        prepared_by_principal_id=ACTOR,
    )
    registry=Registry(offer)
    fake_db={source.PREPARATIONS:prep,
             source.HEADCOUNT:object(),source.HEADCOUNT_EVENTS:object()}
    monkeypatch.setattr(source,"get_database",lambda:fake_db)
    monkeypatch.setattr(source,"HeadcountRequisitionRegistry",lambda *args:object())
    monkeypatch.setattr(source.hiring,"_transaction",
                        lambda fn,read_only=False:fn(registry,"snapshot"))
    decision={"finance":True,"candidate":"SELECTED"}
    def read_sources(tenant,offer_id,registry,session,requisitions,db):
        assert tenant==TENANT and offer_id==OFFER
        return offer,SimpleNamespace(stage=SimpleNamespace(value=decision["candidate"])),None, {
            "checks":{"committed_budget_and_fte":"VERIFIED" if decision["finance"] else "BLOCKED"}
        },"source-digest"
    monkeypatch.setattr(source,"_preparation_sources",read_sources)
    def read(principal=ACTOR):
        return source.project_preparation_my_work(
            tenant_id=TENANT,principal_id=principal,now=NOW)["items"]
    task=read()
    assert len(task)==1
    assert task[0]["work_item_id"]=="AGREEMENT_PREPARE:"+OFFER
    assert task[0]["owner_principal_id"]==ACTOR
    assert task[0]["revision"]==4
    assert "salary" not in str(task)
    assert read("foreign-principal")==[]
    decision["finance"]=False
    assert read()==[]
    decision["finance"]=True
    decision["candidate"]="SCREENING"
    assert read()==[]
    decision["candidate"]="SELECTED"
    prep.present=True
    assert read()==[]
    prep.present=False
    offer.terms.expires_at=NOW
    assert read()==[]


def test_source_outage_never_becomes_verified_empty(monkeypatch):
    monkeypatch.setattr(source,"get_database",lambda:None)
    with pytest.raises(Exception,match="HR23_AGREEMENT_DATABASE_UNAVAILABLE"):
        source.project_preparation_my_work(
            tenant_id=TENANT,principal_id=ACTOR,now=NOW)


# ARTIFACT: tests/unit/test_p0_tenant_agreement_my_work_emission.py
# VERSION: v1.0.0-P0-AGREEMENT-WORK-EMISSION-CERT
# AUTHORITY BOUNDARY: Source-owned task projection only.
# TENANT POSTURE: Exact tenant and principal, no foreign tasks.
# FAIL-CLOSED POSTURE: Missing source cannot become an empty success.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
