"""TITLE: WILSY HR19 contact consent and isolated provider worker tests.
VERSION: v1.0.0-HR19-CONSENT-WORKER-TRUST-CONTRACT
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Verify explicit candidate consent, immutable source reversal, worker
    role denial and unverified SES event rejection without real applicant PII.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr19_interview_consent_worker.py
COLLABORATION / OWNERSHIP: Candidate contact consent, SES dispatch and receipt services.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.0.0-HR19-CONSENT-WORKER-TRUST-CONTRACT exercises exact-tenant
    consent replay/withdrawal and pre-provider IAM/trust denial.
COMPLIANCE: AGENTS.md; POPIA sections 11, 13, 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Fake identities and empty provider clients only.
TENANT BOUNDARY: Exact-tenant consent/source absence, no global fallback.
AUTHORITY BOUNDARY: Worker/candidate authenticators remain independent.
FINANCIAL AUTHORITY BOUNDARY: No monetary execution.
"""
from __future__ import annotations

from copy import deepcopy
from types import SimpleNamespace

import pytest

from tools.eos.saas.hr.interview_contact_consent_registry import (
    InterviewContactConsentRegistry, InterviewConsentConflict,
)
from tools.eos.saas.hr.interview_invitation_ses_worker import (
    InterviewInvitationSesWorker, InterviewDispatchWorkerError,
)
from tools.eos.saas.hr.interview_ses_receipt_consumer import (
    InterviewSesReceiptConsumer, InterviewSesReceiptError,
)


class Collection:
    """Strict isolated Mongo-shaped current/event collection."""

    def __init__(self):
        """Start with empty source records."""
        self.rows=[]

    def create_index(self, *args, **kwargs):
        """Admit only named explicit index declarations."""
        assert kwargs.get("name")

    def find_one(self, predicate, *, session):
        """Read exact source predicate inside caller transaction."""
        assert session is not None
        return next((deepcopy(row) for row in self.rows
             if all(row.get(k)==v for k,v in predicate.items())),None)

    def insert_one(self,row,*,session):
        """Append durable copy rather than aliasing caller data."""
        assert session is not None
        self.rows.append(deepcopy(row))

    def update_one(self,predicate,command,*,session):
        """Require exact current revision compare-and-swap predicate."""
        assert session is not None
        for row in self.rows:
            if all(row.get(k)==v for k,v in predicate.items()):
                row.update(deepcopy(command["$set"]))
                return SimpleNamespace(matched_count=1)
        return SimpleNamespace(matched_count=0)


def test_candidate_contact_consent_is_explicit_replayable_and_revocable():
    """Candidate-authorized source opt-in never derives from contact existence."""
    current,events,tx=Collection(),Collection(),object()
    InterviewContactConsentRegistry.ensure_indexes(current,events)
    store=InterviewContactConsentRegistry(current,events)
    args=dict(
        tenant_id="tenant-A",candidate_id="CND-A",principal_id="candidate-A",
        source_subject_sha3_512="a"*128,
        expected_revision=None,consent=True,idempotency_key="consent-A",
        session=tx,
    )
    first=store.record(**args)
    assert first["status"]=="OPTED_IN" and first["revision"]==1
    assert store.record(**args)==first
    assert store.get(tenant_id="tenant-B",candidate_id="CND-A",session=tx) is None
    with pytest.raises(InterviewConsentConflict,match="DIVERGENT_REPLAY"):
        store.record(**{**args,"consent":False})
    withdrawn=store.record(**{
        **args,"consent":False,"expected_revision":1,
        "idempotency_key":"withdraw-A",
    })
    assert withdrawn["status"]=="WITHDRAWN"
    assert withdrawn["revision"]==2
    assert len(current.rows)==1 and len(events.rows)==2
    assert store.get(tenant_id="tenant-A",candidate_id="CND-A",session=tx)==withdrawn


class FakeSts:
    """Return specific AWS assumed identity for worker IAM admission."""

    def __init__(self, account="000000000000"):
        """Store an independently supplied test AWS account."""
        self.account=account

    def get_caller_identity(self):
        """Provide fake dedicated STS role only, never a browser principal."""
        return {"Account":self.account,"Arn":
            f"arn:aws:sts::{self.account}:assumed-role/InterviewDeliveryRole/test"}


class FakeSes:
    """Count outbound SES requests without sending a real email."""

    def __init__(self):
        """Expose configured region and test call count."""
        self.meta=SimpleNamespace(region_name="af-south-1")
        self.calls=0

    def send_email(self,**kwargs):
        """Return one fake provider acceptance, not delivery."""
        self.calls+=1
        return {"MessageId":"provider-synthetic-001"}


def _worker(*,sts=None,ses=None):
    """Create one synthetic worker with fixed preapproved sender policy."""
    client=SimpleNamespace()
    worker=InterviewInvitationSesWorker(
        mongo_client=client,database=SimpleNamespace(),
        kms_client=SimpleNamespace(),kms_key_id="kms-synthetic",
        sts_client=sts or FakeSts(),ses_client=ses or FakeSes(),
        region="af-south-1",
        expected_role_arn="arn:aws:iam::000000000000:role/InterviewDeliveryRole",
        tenant_sender_policies={
            "tenant-A":{
                "status":"LIVE_VERIFIED","sender_email":"interviews@example.com",
                "candidate_portal_url":"https://example.com/candidate-portal/interviews",
                "configuration_set":"interview-events",
            },
        },
    )
    return worker


def test_dispatch_rejects_foreign_worker_before_provider_call():
    """No source, claim or SES request after STS account mismatch."""
    ses=FakeSes()
    worker=_worker(sts=FakeSts("111111111111"),ses=ses)
    with pytest.raises(InterviewDispatchWorkerError,match="IAM_REGION_DENIED"):
        worker.process_one(tenant_id="tenant-A",invitation_id="IVI-SYNTHETIC")
    assert ses.calls==0


def test_receipt_rejects_unverified_event_without_database_access():
    """Provider 'delivered' flags require independent AWS provenance."""
    consumer=InterviewSesReceiptConsumer(
        mongo_client=SimpleNamespace(),database=SimpleNamespace(),
        sts_client=FakeSts(),region="af-south-1",
        expected_role_arn="arn:aws:iam::000000000000:role/InterviewDeliveryRole",
        tenant_sender_policies={"tenant-A":{
            "status":"LIVE_VERIFIED","sender_email":"interviews@example.com",
        }},
    )
    with pytest.raises(InterviewSesReceiptError,match="TRUST_DENIED"):
        consumer.process_event({
            "source":"untrusted.browser","region":"af-south-1",
            "account":"000000000000","detail-type":"Email Delivered",
            "detail":{"eventType":"Delivery"},
        })


# ARTIFACT: tests/unit/test_hr19_interview_consent_worker.py
# VERSION: v1.0.0-HR19-CONSENT-WORKER-TRUST-CONTRACT
# AUTHORITY BOUNDARY: Synthetic proof of deny gates only; no SES send.
# TENANT POSTURE: Tenant-scoped consent, no cross-tenant visibility.
# FAIL-CLOSED POSTURE: Invalid worker identity and fake event cannot deliver.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
