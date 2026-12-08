"""TITLE: HR23 exact legacy founder employment instruction audit regression.
VERSION: v1.0.1-LEGACY-AUDIT-SOVEREIGN-CERT
EPITOME: Read-only validation of pre-revision-tagged immutable creation event.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr23_legacy_founder_instruction_audit.py
AUTHORITY: EOS source truth, not authorization bypass.
CERTIFICATION / UPDATE DATE: 2026-12-05
CHANGELOG: v1.0.1-LEGACY-AUDIT-SOVEREIGN-CERT retains original-event custody fixtures and adds mandatory sovereign boundary metadata.
HISTORICAL CHANGELOG: v1.0.0-EXACT-LEGACY-CREATION-CUSTODY accepts only an authentic
original event with missing revision, with exact fingerprint and chained amendment.
TENANT BOUNDARY: Synthetic fixtures only.
COLLABORATION / OWNERSHIP: Founder employment agreement router and immutable instruction-event ledger.
COMPLIANCE: AGENTS.md; POPIA section 19; immutable source-evidence safeguards.
SECURITY / PRIVACY POSTURE: Synthetic actor and tenant only; no audit writes or invented revisions.
AUTHORITY BOUNDARY: Does not provide IAM, self-approval or interview permission.
FINANCIAL AUTHORITY BOUNDARY: No financial approval, execution or settlement.
"""
from types import SimpleNamespace
import pytest
from fastapi import HTTPException
from tools.eos.api import founder_employment_agreement_router as target


def setup(monkeypatch, *, first_revision=None, fingerprint="original", second=True):
    actor="principal-A"
    instruction="FEI-"+"A"*32
    record={"tenant_id":target.TENANT,"principal_id":actor,"instruction_id":instruction,
            "status":"PREPARED_AGREEMENT_REQUIRED","revision":2,
            "link_id":"FAL-"+"B"*32,"execution_id":"EXEC-"+"C"*32,
            "command_fingerprint":"original",
            "last_event_type":"FOUNDER_EMPLOYMENT_START_DATE_CHANGED_R2"}
    original={"tenant_id":target.TENANT,"instruction_id":instruction,
              "link_id":record["link_id"],"execution_id":record["execution_id"],
              "command_fingerprint":fingerprint,"actor_principal_id":actor,
              "event_type":"FOUNDER_EMPLOYMENT_AGREEMENT_PREPARATION_REQUESTED"}
    if first_revision is not None: original["revision"]=first_revision
    amendment={"tenant_id":target.TENANT,"instruction_id":instruction,
               "link_id":record["link_id"],"execution_id":record["execution_id"],
               "actor_principal_id":actor,"revision":2,"previous_revision":1,
               "event_type":record["last_event_type"]}
    events=[original]+([amendment] if second else [])
    class Collection:
        def __init__(self,rows): self.rows=rows
        def find_one(self,filter,session):
            def matches(row):
                for k,v in filter.items():
                    if isinstance(v,dict) and "$in" in v:
                        if row.get(k) not in v["$in"]: return False
                    elif row.get(k)!=v: return False
                return True
            return next((row for row in self.rows if matches(row)),None)
    monkeypatch.setattr(target,"_require_canonical_founder_designation",lambda **kwargs:None)
    monkeypatch.setattr(target.instructions_source,"_sources",
        lambda:(None,None,None,None,Collection([record]),Collection(events)))
    monkeypatch.setattr(target.instructions_source,"_current_link",
        lambda **kwargs:{"link_id":record["link_id"]})
    return actor,instruction


@pytest.mark.parametrize("revision",[None,1])
def test_legacy_or_explicit_first_revision_matches_immutable_chain(monkeypatch,revision):
    actor,instruction=setup(monkeypatch,first_revision=revision)
    row,link=target._instruction(actor,instruction,2,None)
    assert row["revision"]==2
    assert link["link_id"]==row["link_id"]


@pytest.mark.parametrize("revision,fp,second",[
    (0,"original",True),(3,"original",True),
    (None,"forged",True),(None,"original",False),
])
def test_missing_or_tampered_custody_still_fails_closed(monkeypatch,revision,fp,second):
    actor,instruction=setup(monkeypatch,first_revision=revision,fingerprint=fp,second=second)
    with pytest.raises(HTTPException) as err:
        target._instruction(actor,instruction,2,None)
    assert err.value.status_code==409
    assert err.value.detail=="FOUNDER_AGREEMENT_INSTRUCTION_AUDIT_UNVERIFIED"


# ARTIFACT: tests/unit/test_hr23_legacy_founder_instruction_audit.py
# VERSION: v1.0.1-LEGACY-AUDIT-SOVEREIGN-CERT
# AUTHORITY BOUNDARY: Read-only synthetic source custody certification.
# TENANT POSTURE: Canonical synthetic test tenant, no global tenant override.
# FAIL-CLOSED POSTURE: Missing or forged source event is rejected.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
