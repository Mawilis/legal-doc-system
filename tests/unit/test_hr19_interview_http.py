"""TITLE: WILSY HR19 guarded interview HTTP command tests.
VERSION: v1.20.0-FOUNDER-REPLAY-MOCK-CONTRACT
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Certify source, panel, and scorecard gates before interview mutation.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr19_interview_http.py
COLLABORATION / OWNERSHIP: tools.eos.api.interview_session_router.
CERTIFICATION / UPDATE DATE: 2026-12-24.
CHANGELOG: v1.20.0-FOUNDER-REPLAY-MOCK-CONTRACT updates the authenticated Founder command fixture for exact-selection lookup before idempotent replay.
CHANGELOG: v1.8.0-UTC-AWARE-DIRECTOR-SOURCE-CERT asserts the active office-holder reader requests explicit UTC-aware BSON decoding.\nCHANGELOG: v1.7.0-SELECTION-APPROVER-PROJECTION verifies exact-tenant current HR Director office-holder discovery, migration deduplication and exclusion of future/foreign capacities.
CHANGELOG: v1.6.0-HR-SINGLE-OFFICE-HOLDER-GOVERNANCE verifies exact-tenant current HR Director capacity, sole-office-holder admission, multi-director distinct-selector posture, future effective dates, and malformed-source denial.\nCHANGELOG: v1.5.0-BOOKING-PYDANTIC-FIELD-CONTRACT guarantees meeting references are a registered strict Pydantic field, accepts existing values and omitted draft values, and rejects unknown inputs.
CHANGELOG: v1.4.0-NAMED-INTERVIEW-PANEL-OPTIONS-CERT verifies exact-candidate authorized named reviewer choices, filtered denied principals, and same-tenant profile readback.
CHANGELOG: v1.4.0-NAMED-INTERVIEW-PANEL-OPTIONS-CERT certifies successful authenticated completion releases the exact tenant's panel reservation within the same source transaction; rejects premature slot claim.\nHISTORICAL CHANGELOG: v1.2.0-HR19-PANEL-COMPLETE-CONTRACT verifies that source-authorized completion cannot bypass missing panel recommendations or scorecard digest checks.\nHISTORICAL CHANGELOG: v1.1.0-HR19-CURRENT-PANEL-SOURCE-REGRESSION asserts current reviewer authority rejection through exact source admission and retains independent scorecard completion gates.\nHISTORICAL CHANGELOG: v1.0.0-HR19-AUTHORITY-HTTP-UNIT tests direct operation denial
    and current reviewer scorecard conditions without pretending to test IAM.
COMPLIANCE: AGENTS.md; POPIA section 19.
SECURITY / PRIVACY POSTURE: Synthetic identity and source records; no applicant PII.
TENANT BOUNDARY: Exact context tenant is passed to all source reads/commands.
AUTHORITY BOUNDARY: The HTTP authentication dependency itself is not bypassed
    in production; direct-call tests exercise post-admission business conditions.
FINANCIAL AUTHORITY BOUNDARY: No hiring payment authorization.
"""
from __future__ import annotations

import asyncio
from datetime import datetime, timezone, timedelta
from types import SimpleNamespace

from fastapi import HTTPException
import pytest

from tools.eos.api import interview_session_router as route
from tools.eos.saas.domain.hiring_lifecycle import CandidateStage
from tools.eos.saas.domain.headcount_requisition import RequisitionStatus

IDENTITY = SimpleNamespace(identity_id="reviewer-A")
CONTEXT = SimpleNamespace(tenant_id="tenant-A", identity=IDENTITY)


class FakeHiring:
    """Expose current source candidate state for command admission."""

    def get_candidate(self, *, tenant_id, candidate_id, session):
        """Assert transaction-bound exact tenant and return source candidate."""
        assert tenant_id == "tenant-A" and candidate_id == "CND-A" and session is not None
        return SimpleNamespace(
            stage=CandidateStage.INTERVIEW, revision=3, requisition_id="REQ-A",
        )


class FakeRequisitions:
    """Expose approved exact-tenant headcount for candidate admission."""

    def get(self, *, tenant_id, requisition_id, session):
        """Assert no alternate tenant or requisition is inferred."""
        assert tenant_id == "tenant-A" and requisition_id == "REQ-A"
        return SimpleNamespace(status=RequisitionStatus.APPROVED)


class FakeSessions:
    """Provide a fixed source-owned interview record for transition tests."""

    def __init__(self, panel=None, creator="reviewer-A"):
        """Initialize a source record without email, credentials or PII."""
        self.panel = panel or ["reviewer-A"]
        self.creator = creator
        self.transitions = []
        self.slot_releases = []

    def get(self, *, tenant_id, interview_id, session):
        """Project only exact tenant/candidate source evidence."""
        assert tenant_id == "tenant-A" and interview_id == "IVS-" + "A" * 32
        return {
            "tenant_id": tenant_id, "interview_id": interview_id,
            "candidate_id": "CND-A", "requisition_id": "REQ-A",
            "candidate_revision": 3,
            "created_by_principal_id": self.creator,
            "booking": {"panel_principal_ids": self.panel},
            "revision": 4, "status": "IN_PROGRESS",
        }

    def transition(self, **kwargs):
        """Record the authorized command only after all gates pass."""
        self.transitions.append(kwargs)
        return {"interview_id": kwargs["interview_id"], "revision": 5,
                "tenant_id": kwargs["tenant_id"], "status": kwargs["target_status"]}


def body(status="COMPLETED"):
    """Construct strict exact-revision HTTP command without authority fields."""
    return route.InterviewTransition(
        expected_revision=4, target_status=status, reason_code="session-finished",
    )


def _invoke(monkeypatch, sessions, db):
    """Run post-dependency command in synthetic authenticated transaction."""
    def execute(callback, *, mutate):
        assert mutate is True
        return callback(sessions, FakeHiring(), FakeRequisitions(), object())

    class VerifiedPanelSlots:
        """Observe exact tenant transactional slot releases, not fake approval."""

        def release(self, *, tenant_id, interview_id, session):
            assert tenant_id=="tenant-A"
            assert interview_id=="IVS-"+"A"*32
            assert session is not None
            sessions.slot_releases.append(interview_id)

        def reserve(self, **kwargs):
            raise AssertionError("completion cannot claim a new appointment")

    monkeypatch.setattr(route, "_panel_slot_registry", lambda db: VerifiedPanelSlots())
    monkeypatch.setattr(route, "_source_transaction", execute)
    monkeypatch.setattr(route, "get_database", lambda: db)
    return asyncio.run(route.transition_interview(
        candidate_id="CND-A", interview_id="IVS-" + "A" * 32,
        body=body(), idempotency_key="complete-CND-A-4",
        context=CONTEXT,
    ))


def test_complete_fails_without_panel_recommendation(monkeypatch):
    """Completion must deny before score lookup if panel review is incomplete."""
    class NoPanelRecommendations:
        """Return absence from canonical source, never assume completion."""

        def panel(self, *, tenant_id, interview_id, session):
            """Preserve tenant and interview scope while reporting no records."""
            assert tenant_id == "tenant-A"
            return []

    monkeypatch.setattr(route, "_outcomes", lambda: NoPanelRecommendations())
    sessions = FakeSessions()
    with pytest.raises(HTTPException) as error:
        _invoke(monkeypatch, sessions, {})
    assert error.value.status_code == 409
    assert error.value.detail == "INTERVIEW_PANEL_RECOMMENDATIONS_REQUIRED"
    assert not sessions.transitions


def test_complete_accepts_every_verified_reviewer_scorecard(monkeypatch):
    """Completed requires a recommendation and matching immutable scorecard."""
    class PanelRecommendations:
        """Provide one exact assigned reviewer source recommendation."""

        def panel(self, *, tenant_id, interview_id, session):
            """Return only the current interview reviewer and digest evidence."""
            assert tenant_id == "tenant-A"
            return [{
                "interview_id": "IVS-" + "A" * 32,
                "candidate_id": "CND-A", "candidate_revision": 3,
                "reviewer_principal_id": "reviewer-A",
                "scorecard_id": "ISC-" + "F" * 32,
                "scorecard_fingerprint": "f" * 128,
            }]

    class VerifiedScorecards:
        """Simulate canonical authenticated exact scorecard verification."""

        def __init__(self, records, events):
            """Consume the existing exact Mongo custody collections."""
            assert records is not None and events is not None

        def get(self, *, tenant_id, candidate_id, scorecard_id, session):
            """Return digest-verified current panel evidence."""
            assert tenant_id == "tenant-A" and candidate_id == "CND-A"
            return {"candidate_revision": 3, "reviewer_principal_id": "reviewer-A",
                    "fingerprint": "f" * 128}

    monkeypatch.setattr(route, "_outcomes", lambda: PanelRecommendations())
    monkeypatch.setattr(route, "InterviewScorecardRegistry", VerifiedScorecards)
    sessions = FakeSessions()
    response = _invoke(monkeypatch, sessions, {
        route.SCORECARD_COLLECTION: object(), route.SCORECARD_EVENTS: object(),
    })
    assert response["status"] == "COMPLETED"
    assert len(sessions.transitions) == 1
    assert sessions.transitions[0]["tenant_id"] == "tenant-A"
    assert sessions.slot_releases==['IVS-'+'A'*32]


def test_complete_rejects_scorecard_digest_mismatch(monkeypatch):
    """A forged scorecard fingerprint never authorizes interview closure."""
    class PanelRecommendations:
        """Return a recommendation with an intentionally mismatching digest."""

        def panel(self, **kwargs):
            """Return one assigned review from the correct tenant."""
            return [{
                "interview_id": "IVS-" + "A" * 32,
                "candidate_id": "CND-A", "candidate_revision": 3,
                "reviewer_principal_id": "reviewer-A",
                "scorecard_id": "ISC-" + "F" * 32,
                "scorecard_fingerprint": "a" * 128,
            }]

    class VerifiedScorecards:
        """Return a different immutable evidence digest."""

        def __init__(self, records, events):
            """Accept injected exact source dependencies."""
            assert records is not None and events is not None

        def get(self, **kwargs):
            """Represent authenticated source readback that contradicts review."""
            return {"candidate_revision": 3, "reviewer_principal_id": "reviewer-A",
                    "fingerprint": "b" * 128}

    monkeypatch.setattr(route, "_outcomes", lambda: PanelRecommendations())
    monkeypatch.setattr(route, "InterviewScorecardRegistry", VerifiedScorecards)
    sessions = FakeSessions()
    with pytest.raises(HTTPException) as error:
        _invoke(monkeypatch, sessions, {
            route.SCORECARD_COLLECTION: object(), route.SCORECARD_EVENTS: object(),
        })
    assert error.value.status_code == 409
    assert error.value.detail == "INTERVIEW_PANEL_SCORECARD_MISMATCH"
    assert not sessions.transitions


def test_panel_member_cannot_mutate_another_panel(monkeypatch):
    """Candidate transition IAM cannot bypass interview panel assignment."""
    sessions = FakeSessions(panel=["reviewer-B"], creator="reviewer-B")

    def execute(callback, *, mutate):
        """Supply current role-bound source to the post-auth command."""
        return callback(sessions, FakeHiring(), FakeRequisitions(), object())

    monkeypatch.setattr(route, "_source_transaction", execute)
    with pytest.raises(HTTPException) as error:
        asyncio.run(route.transition_interview(
            candidate_id="CND-A", interview_id="IVS-" + "A" * 32,
            body=body("CANCELLED"), idempotency_key="cancel-CND-A-4",
            context=CONTEXT,
        ))
    assert error.value.status_code == 403
    assert not sessions.transitions


def test_interview_booking_accepts_existing_meeting_reference_and_optional_draft_reference():
    """Pydantic must register location_reference, not swallow it in a comment."""
    start = datetime(2027, 1, 2, 10, tzinfo=timezone.utc)
    base = {
        "interview_type": "STRUCTURED", "channel": "VIDEO",
        "starts_at": start, "ends_at": start + timedelta(minutes=60),
        "panel_principal_ids": ["reviewer-A"],
        "competency_codes": ["role_competence"],
    }
    assert "location_reference" in route.InterviewBooking.model_fields
    approved = route.InterviewBooking(
        **base, location_reference="approved-reference"
    )
    assert approved.location_reference == "approved-reference"
    draft = route.InterviewBooking(**base)
    assert draft.location_reference == ""
    with pytest.raises(Exception, match="extra_forbidden"):
        route.InterviewBooking(**base, unrecognized_provider_token="not-authorized")


def test_reject_unverified_panel_source_before_any_create(monkeypatch):
    """A browser cannot assign unverified second principals by request body."""
    start = datetime(2027, 1, 2, 10, tzinfo=timezone.utc)
    proposal = route.InterviewBooking(
        interview_type="STRUCTURED", channel="VIDEO",
        location_reference="approved-reference",
        starts_at=start, ends_at=start + timedelta(minutes=60),
        panel_principal_ids=["reviewer-B"],
        competency_codes=["role_competence"],
    )
    route._admit_panel(proposal, IDENTITY.identity_id)
    monkeypatch.setattr(route, "get_database", lambda: object())

    def deny(**kwargs):
        """Reject missing independently held IAM without inserting assignments."""
        assert kwargs["tenant_id"] == "tenant-A"
        assert kwargs["principal_ids"] == ["reviewer-B"]
        raise route.InterviewPanelDenied()

    monkeypatch.setattr(route, "verify_interview_panel", deny)
    with pytest.raises(HTTPException) as error:
        route._verify_panel_current(proposal, "tenant-A", object())
    assert error.value.status_code == 403
    assert error.value.detail == "INTERVIEW_PANEL_AUTHORITY_DENIED"


def test_named_panel_options_only_disclose_current_authorized_same_tenant_reviewers(monkeypatch):
    """Return display names only after both candidate IAM and reviewer authority."""
    class Cursor:
        def __init__(self, rows):
            self.rows = rows

        def sort(self, *_):
            return self

        def skip(self, offset):
            self.rows = self.rows[offset:]
            return self

        def limit(self, count):
            self.rows = self.rows[:count]
            return self

        def __iter__(self):
            return iter(self.rows)

    class Members:
        def find(self, predicate, projection, *, session):
            assert predicate == {"tenant_id": "tenant-A", "status": "ACTIVE"}
            assert session is not None and projection["principal_id"] == 1
            return Cursor([
                {"principal_id": "reviewer-A"},
                {"principal_id": "reviewer-B"},
                {"principal_id": "reviewer-C"},
            ])

    class Users:
        def find(self, predicate, projection, *, session):
            assert predicate["tenantId"] == "tenant-A"
            assert session is not None and projection["firstName"] == 1
            principal = predicate["$or"][0]["user_id"]
            return Cursor([{
                "tenantId": "tenant-A", "user_id": principal,
                "firstName": "Alex" if principal == "reviewer-B" else "Robin",
                "lastName": "Taylor",
            }])

    db = {"tenant_memberships": Members(), "users": Users()}
    monkeypatch.setattr(route, "get_database", lambda: db)

    checked = []
    def verify(**kwargs):
        checked.extend(kwargs["principal_ids"])
        assert kwargs["tenant_id"] == "tenant-A"
        if kwargs["principal_ids"] == ["reviewer-C"]:
            raise route.InterviewPanelDenied()
        return tuple(kwargs["principal_ids"])

    monkeypatch.setattr(route, "verify_interview_panel", verify)
    monkeypatch.setattr(route, "_source_transaction",
        lambda callback, *, mutate: callback(
            FakeSessions(), FakeHiring(), FakeRequisitions(), object()
        ) if mutate is False else None)

    page = asyncio.run(route.list_interview_panel_options(
        candidate_id="CND-A", limit=50, offset=0, context=CONTEXT,
    ))
    assert page["schema"] == "WILSY-HR-INTERVIEW-PANEL-OPTIONS/V1"
    assert page["tenant_id"] == "tenant-A"
    assert page["principal_id"] == "reviewer-A"
    assert page["candidate_id"] == "CND-A"
    assert page["has_more"] is False
    assert checked == ["reviewer-A", "reviewer-B", "reviewer-C"]
    assert [(row["first_name"], row["last_name"]) for row in page["items"]] == [
        ("Robin", "Taylor"), ("Alex", "Taylor"),
    ]
    assert "reviewer-C" not in [row["principal_id"] for row in page["items"]]


class DirectorRoleRows:
    """Minimal exact-scope source for current tenant business-role snapshots."""

    def __init__(self, rows):
        self.rows = rows

    def find(self, query, *, session):
        assert session is not None
        return [row.copy() for row in self.rows if all(
            row.get(key) == value for key, value in query.items()
        )]


class DirectorRoleDatabase:
    """Expose legacy and multi-capacity projections without cross-tenant rows."""

    def __init__(self, legacy=(), multi=()):
        self.collections = {
            route.TENANT_BUSINESS_ROLE_COLLECTION: DirectorRoleRows(list(legacy)),
            route.TENANT_BUSINESS_ROLE_MULTI_COLLECTION: DirectorRoleRows(list(multi)),
        }

    def get_collection(self, name, **kwargs):
        options = kwargs.get("codec_options")
        assert options is not None
        assert options.tz_aware is True
        assert options.tzinfo == timezone.utc
        return self.collections[name]


def _director_role(principal, *, tenant="tenant-A", effective_at=None, status="ACTIVE"):
    """Build one synthetic, time-bounded HR Director business-role fact."""
    return {
        "principal_id": principal, "tenant_id": tenant,
        "business_role": "tenant_hr_director", "status": status,
        "revision": 1, "effective_at": effective_at or datetime.now(timezone.utc) - timedelta(days=1),
        "revoked_at": None,
    }


def test_selection_approver_projection_lists_only_current_exact_tenant_office_holders():
    """Approver discovery deduplicates role migrations and excludes future/foreign actors."""
    db = DirectorRoleDatabase(
        legacy=[_director_role("director-A")],
        multi=[
            _director_role("director-A"),
            _director_role("director-B", effective_at=datetime.now(timezone.utc) + timedelta(days=1)),
            _director_role("foreign", tenant="tenant-B"),
        ],
    )
    assert route._active_hr_director_principals(
        database=db, tenant_id="tenant-A", session=object(),
    ) == {"director-A"}


def test_single_active_hr_director_is_resolved_from_current_tenant_sources():
    """Legacy/multi migration overlap for one principal is one office-holder."""
    principal = "director-A"
    db = DirectorRoleDatabase(
        legacy=[_director_role(principal)],
        multi=[_director_role(principal), _director_role("foreign", tenant="tenant-B")],
    )
    assert route._selection_authority_basis(
        database=db, tenant_id="tenant-A", selector_principal_id=principal,
        session=object(),
    ) == "SOLE_HR_DIRECTOR"


def test_multiple_active_hr_directors_keep_distinct_checker_governance():
    """Two current office-holders do not trigger the sole-director exception."""
    db = DirectorRoleDatabase(multi=[
        _director_role("director-A"), _director_role("director-B"),
    ])
    assert route._selection_authority_basis(
        database=db, tenant_id="tenant-A", selector_principal_id="director-A",
        session=object(),
    ) == "INDEPENDENT_HR_DIRECTOR"


def test_future_hr_director_capacity_does_not_count_as_current_office_holder():
    """A future appointment cannot manufacture a second current approver."""
    db = DirectorRoleDatabase(multi=[
        _director_role("director-A"),
        _director_role("director-B", effective_at=datetime.now(timezone.utc) + timedelta(days=1)),
    ])
    assert route._selection_authority_basis(
        database=db, tenant_id="tenant-A", selector_principal_id="director-A",
        session=object(),
    ) == "SOLE_HR_DIRECTOR"


def test_non_holder_cannot_use_single_director_selection_path():
    """The single-office-holder basis is not a role grant."""
    db = DirectorRoleDatabase(multi=[_director_role("director-A")])
    with pytest.raises(HTTPException) as error:
        route._selection_authority_basis(
            database=db, tenant_id="tenant-A", selector_principal_id="other",
            session=object(),
        )
    assert error.value.status_code == 403
    assert error.value.detail == "HR_DIRECTOR_CAPACITY_NOT_CURRENT"


def test_malformed_current_director_record_fails_closed():
    """Malformed capacity evidence cannot reduce the apparent office-holder count."""
    row = _director_role("director-A")
    row["effective_at"] = "not-a-timestamp"
    db = DirectorRoleDatabase(multi=[row])
    with pytest.raises(HTTPException) as error:
        route._selection_authority_basis(
            database=db, tenant_id="tenant-A", selector_principal_id="director-A",
            session=object(),
        )
    assert error.value.status_code == 503
    assert error.value.detail == "HR_DIRECTOR_CAPACITY_SOURCE_INVALID"



def test_reference_check_evidence_binds_completed_round_panel_scorecard_and_recommendation(monkeypatch):
    """Generate one proof only when all exact-tenant panel source records match."""
    from tools.eos.api import hiring_lifecycle_router as hiring

    tenant, candidate, requisition = "tenant-A", "CND-A", "REQ-A"
    interview_id, reviewer = "IVS-" + "A" * 32, "reviewer-A"
    scorecard_id = "IRS-" + "B" * 32
    scorecard_fingerprint = "a" * 128
    recommendation_fingerprint = "b" * 128
    interview = {
        "tenant_id": tenant, "interview_id": interview_id,
        "candidate_id": candidate, "requisition_id": requisition,
        "candidate_revision": 4, "revision": 7, "status": "COMPLETED",
        "booking": {"panel_principal_ids": [reviewer]},
    }
    scorecard = {
        "tenant_id": tenant, "candidate_id": candidate,
        "candidate_revision": 4, "interview_id": interview_id,
        "interview_revision": 6, "reviewer_principal_id": reviewer,
        "scorecard_id": scorecard_id, "fingerprint": scorecard_fingerprint,
    }
    recommendation = {
        "tenant_id": tenant, "interview_id": interview_id,
        "candidate_id": candidate, "candidate_revision": 4,
        "interview_revision": 6, "reviewer_principal_id": reviewer,
        "scorecard_id": scorecard_id,
        "scorecard_fingerprint": scorecard_fingerprint,
        "recommendation": "ADVANCE", "fingerprint": recommendation_fingerprint,
    }

    class Cursor(list):
        def limit(self, count):
            return Cursor(self[:count])

    class Collection:
        def find(self, predicate, session=None):
            assert predicate == {
                "tenant_id": tenant, "candidate_id": candidate,
                "candidate_revision": 4, "requisition_id": requisition,
                "status": "COMPLETED",
            }
            assert session is not None
            return Cursor([{"interview_id": interview_id}])

    class Database:
        def get_collection(self, name, **options):
            return Collection()

    class Sessions:
        def __init__(self, *args):
            pass

        def get(self, *, tenant_id, interview_id, session):
            assert (tenant_id, interview_id) == (tenant, interview_id_expected)
            assert session is not None
            return interview

    class Outcomes:
        rows = [recommendation]

        def __init__(self, *args):
            pass

        def panel(self, *, tenant_id, interview_id, session):
            assert (tenant_id, interview_id) == (tenant, interview_id_expected)
            assert session is not None
            return self.rows

    class Scorecards:
        rows = [scorecard]

        def __init__(self, *args):
            pass

        def list_candidate(self, *, tenant_id, candidate_id, limit, offset, session):
            assert (tenant_id, candidate_id, limit, offset) == (tenant, candidate, 100, 0)
            assert session is not None
            return {"items": self.rows, "total": len(self.rows), "hasMore": False}

    interview_id_expected = interview_id
    monkeypatch.setattr(hiring, "_verify_completed_interview_rounds", lambda **kwargs: None)
    monkeypatch.setattr(hiring, "InterviewSessionRegistry", Sessions)
    monkeypatch.setattr(hiring, "InterviewOutcomeRegistry", Outcomes)
    monkeypatch.setattr(hiring, "InterviewRoundScorecardRegistry", Scorecards)

    reference, fingerprint = hiring._verified_completed_interview_evidence(
        database=Database(), collection_options={}, tenant_id=tenant,
        candidate_id=candidate, candidate_revision=4,
        requisition_id=requisition, tx=object(),
    )
    assert reference == f"interview-evidence://{candidate}/4"
    assert len(fingerprint) == 128
    assert set(fingerprint) <= set("0123456789abcdef")

    Outcomes.rows = []
    with pytest.raises(HTTPException) as missing_panel:
        hiring._verified_completed_interview_evidence(
            database=Database(), collection_options={}, tenant_id=tenant,
            candidate_id=candidate, candidate_revision=4,
            requisition_id=requisition, tx=object(),
        )
    assert missing_panel.value.status_code == 409
    assert missing_panel.value.detail == "INTERVIEW_PANEL_RECOMMENDATIONS_INCOMPLETE"



def test_canonical_founder_first_hire_selection_uses_durable_designation_not_hr_director(monkeypatch):
    """Canonical Founder can record an explicit first-hire decision without inventing an HR Director."""
    from tools.eos.saas.domain.headcount_requisition import WILSY_COMPANY_TENANT_ID

    interview_id = "IVS-" + "A" * 32
    candidate_id = "CND-A"
    principal_id = "founder-A"
    context = SimpleNamespace(
        tenant_id=WILSY_COMPANY_TENANT_ID,
        identity=SimpleNamespace(identity_id=principal_id),
        decision=SimpleNamespace(business_role="tenant_owner"),
    )
    class Sessions:
        def get(self, *, tenant_id, interview_id, session):
            assert tenant_id == WILSY_COMPANY_TENANT_ID
            assert session is not None
            return {
                "candidate_id": candidate_id, "requisition_id": "REQ-A",
                "status": "COMPLETED", "booking": {"panel_principal_ids": ["reviewer-A"]},
            }
    class Hiring:
        def get_candidate(self, *, tenant_id, candidate_id, session):
            assert tenant_id == WILSY_COMPANY_TENANT_ID
            return SimpleNamespace(stage=CandidateStage.REFERENCE_CHECK,
                                   revision=5, requisition_id="REQ-A")
    class Requisitions:
        def get(self, *, tenant_id, requisition_id, session):
            assert tenant_id == WILSY_COMPANY_TENANT_ID
            return SimpleNamespace(status=RequisitionStatus.APPROVED)
    class Outcomes:
        def get_selection(self, **kwargs):
            raise route.InterviewOutcomeNotFound("INTERVIEW_SELECTION_NOT_FOUND")
        def panel(self, **kwargs):
            return [{"recommendation": "ADVANCE"}]
        def decide(self, **kwargs):
            assert kwargs["authority_basis"] == "CANONICAL_FOUNDER_FIRST_HIRE"
            assert kwargs["founder_exception_acknowledged"] is True
            assert kwargs["selector_principal_id"] == principal_id
            assert kwargs["decision"] == "APPROVE"
            assert kwargs["candidate_revision"] == 5
            return {"status": "APPROVED", "authority_basis": kwargs["authority_basis"]}
    class CountSource:
        def __init__(self, expected, count=0):
            self.expected, self.count = expected, count
        def count_documents(self, predicate, *, session):
            assert predicate == self.expected
            assert session is not None
            return self.count
    class Database:
        def get_collection(self, name):
            if name == "employees":
                return CountSource({"tenantId": WILSY_COMPANY_TENANT_ID})
            if name == route.SELECTION_COLLECTION:
                return CountSource({"tenant_id": WILSY_COMPANY_TENANT_ID,
                                    "authority_basis": "CANONICAL_FOUNDER_FIRST_HIRE",
                                    })
            raise AssertionError("unexpected collection " + name)
    monkeypatch.setattr(route, "get_database", lambda: Database())
    monkeypatch.setattr(route, "_require_canonical_founder_designation",
                        lambda **kwargs: None)
    monkeypatch.setattr(route, "_outcomes", lambda: Outcomes())
    monkeypatch.setattr(route, "_source_transaction",
        lambda callback, *, mutate: callback(Sessions(), Hiring(), Requisitions(), object()))
    body = route.FounderFirstHireSelectionBody(
        expected_candidate_revision=5, decision="APPROVE",
        reason_code="Founder first-hire decision after completed panel review",
        founder_exception_acknowledged=True,
    )
    result = route.decide_founder_first_hire_selection(
        candidate_id, interview_id, body, "founder-first-hire-5", context,
    )
    assert result["authority_basis"] == "CANONICAL_FOUNDER_FIRST_HIRE"


def test_any_recorded_founder_first_hire_decision_consumes_the_one_time_exception():
    """A rejected Founder decision is final for the one-time first-hire route too."""
    from tools.eos.saas.domain.headcount_requisition import WILSY_COMPANY_TENANT_ID

    class CountSource:
        def __init__(self, count):
            self.count = count
        def count_documents(self, predicate, *, session):
            assert session is not None
            if predicate == {"tenantId": WILSY_COMPANY_TENANT_ID}:
                return 0
            assert predicate == {
                "tenant_id": WILSY_COMPANY_TENANT_ID,
                "authority_basis": "CANONICAL_FOUNDER_FIRST_HIRE",
            }
            return self.count
    class Database:
        def __init__(self, prior):
            self.prior = prior
        def get_collection(self, name):
            if name == "employees":
                return CountSource(0)
            if name == route.SELECTION_COLLECTION:
                return CountSource(self.prior)
            raise AssertionError("unexpected collection " + name)

    assert route._is_first_hire(
        database=Database(0), tenant_id=WILSY_COMPANY_TENANT_ID, session=object(),
    ) is True
    assert route._is_first_hire(
        database=Database(1), tenant_id=WILSY_COMPANY_TENANT_ID, session=object(),
    ) is False


def test_canonical_founder_authority_projection_does_not_require_an_hr_director(monkeypatch):
    """A verified canonical Founder gets the one-time route without reading director capacity."""
    import asyncio
    from tools.eos.saas.domain.headcount_requisition import WILSY_COMPANY_TENANT_ID

    interview_id = "IVS-" + "A" * 32
    candidate_id = "CND-A"
    principal_id = "founder-A"
    context = SimpleNamespace(
        tenant_id=WILSY_COMPANY_TENANT_ID,
        identity=SimpleNamespace(identity_id=principal_id),
        decision=SimpleNamespace(business_role="tenant_owner"),
    )
    class Sessions:
        def get(self, *, tenant_id, interview_id, session):
            assert tenant_id == WILSY_COMPANY_TENANT_ID
            return {
                "candidate_id": candidate_id, "requisition_id": "REQ-A",
                "status": "COMPLETED", "booking": {"panel_principal_ids": ["reviewer-A"]},
            }
    class Hiring:
        def get_candidate(self, *, tenant_id, candidate_id, session):
            return SimpleNamespace(stage=CandidateStage.REFERENCE_CHECK,
                                   revision=5, requisition_id="REQ-A")
    class Requisitions:
        def get(self, *, tenant_id, requisition_id, session):
            return SimpleNamespace(status=RequisitionStatus.APPROVED)
    class CountSource:
        def __init__(self, expected, count=0):
            self.expected, self.count = expected, count
        def count_documents(self, predicate, *, session):
            assert predicate == self.expected
            assert session is not None
            return self.count
    class Database:
        def get_collection(self, name):
            if name == "employees":
                return CountSource({"tenantId": WILSY_COMPANY_TENANT_ID})
            if name == route.SELECTION_COLLECTION:
                return CountSource({
                    "tenant_id": WILSY_COMPANY_TENANT_ID,
                    "authority_basis": "CANONICAL_FOUNDER_FIRST_HIRE",
                })
            raise AssertionError("unexpected collection " + name)
    monkeypatch.setattr(route, "get_database", lambda: Database())
    monkeypatch.setattr(route, "_require_canonical_founder_designation",
                        lambda **kwargs: None)
    class Outcomes:
        def get_selection(self, **kwargs):
            raise route.InterviewOutcomeNotFound("INTERVIEW_SELECTION_NOT_FOUND")
    monkeypatch.setattr(route, "_outcomes", lambda: Outcomes())
    monkeypatch.setattr(route, "_active_hr_director_principals",
                        lambda **kwargs: (_ for _ in ()).throw(AssertionError("HR Director lookup is not part of canonical Founder authority")))
    monkeypatch.setattr(route, "_source_transaction",
        lambda callback, *, mutate: callback(Sessions(), Hiring(), Requisitions(), object()))

    result = asyncio.run(route.read_interview_selection_authority(
        candidate_id, interview_id, context,
    ))
    assert result["authority_basis"] == "CANONICAL_FOUNDER_FIRST_HIRE"
    assert result["decision_route"] == "FOUNDER_FIRST_HIRE"
    assert result["candidate_revision"] == 5
    assert result["items"] == [{
        "principal_id": principal_id,
        "display_name": "Verified canonical Founder",
        "capacity": "founder_first_hire",
    }]


def test_existing_founder_first_hire_decision_revalidates_original_founder_for_hr_handoff(monkeypatch):
    """HR readback can verify a recorded Founder decision without reopening it or querying Directors."""
    import asyncio
    from tools.eos.saas.domain.headcount_requisition import WILSY_COMPANY_TENANT_ID

    interview_id = "IVS-" + "A" * 32
    candidate_id = "CND-A"
    founder_id = "founder-A"
    context = SimpleNamespace(
        tenant_id=WILSY_COMPANY_TENANT_ID,
        identity=SimpleNamespace(identity_id="hr-manager-A"),
        decision=SimpleNamespace(business_role="tenant_hr_manager"),
    )
    class Sessions:
        def get(self, *, tenant_id, interview_id, session):
            return {
                "candidate_id": candidate_id, "requisition_id": "REQ-A",
                "status": "COMPLETED", "booking": {"panel_principal_ids": ["reviewer-A"]},
            }
    class Hiring:
        def get_candidate(self, *, tenant_id, candidate_id, session):
            return SimpleNamespace(stage=CandidateStage.REFERENCE_CHECK,
                                   revision=5, requisition_id="REQ-A")
    class Requisitions:
        def get(self, *, tenant_id, requisition_id, session):
            return SimpleNamespace(status=RequisitionStatus.APPROVED)
    class Outcomes:
        def get_selection(self, *, tenant_id, interview_id, session):
            assert tenant_id == WILSY_COMPANY_TENANT_ID
            return {
                "tenant_id": tenant_id, "candidate_id": candidate_id,
                "interview_id": interview_id, "candidate_revision": 5,
                "authority_basis": "CANONICAL_FOUNDER_FIRST_HIRE",
                "selector_principal_id": founder_id, "decision": "APPROVE",
            }
    class Database:
        def get_collection(self, name):
            raise AssertionError("employee ledger is not needed to revalidate a recorded decision")
    verified = []
    monkeypatch.setattr(route, "get_database", lambda: Database())
    monkeypatch.setattr(route, "_outcomes", lambda: Outcomes())
    monkeypatch.setattr(route, "_require_canonical_founder_designation",
                        lambda **kwargs: verified.append(kwargs["principal_id"]))
    monkeypatch.setattr(route, "_active_hr_director_principals",
                        lambda **kwargs: (_ for _ in ()).throw(AssertionError("HR Director lookup must not replace Founder readback")))
    monkeypatch.setattr(route, "_source_transaction",
        lambda callback, *, mutate: callback(Sessions(), Hiring(), Requisitions(), object()))

    result = asyncio.run(route.read_interview_selection_authority(
        candidate_id, interview_id, context,
    ))
    assert verified == [founder_id]
    assert result["authority_basis"] == "CANONICAL_FOUNDER_FIRST_HIRE"
    assert result["decision_route"] == "FOUNDER_FIRST_HIRE"
    assert result["items"][0]["principal_id"] == founder_id


def test_founder_first_hire_exact_replay_is_allowed_after_one_time_decision(monkeypatch):
    """The same idempotency key can recover its receipt; a fresh key cannot reopen the decision."""
    from tools.eos.saas.domain.headcount_requisition import WILSY_COMPANY_TENANT_ID

    interview_id = "IVS-" + "A" * 32
    candidate_id = "CND-A"
    principal_id = "founder-A"
    context = SimpleNamespace(
        tenant_id=WILSY_COMPANY_TENANT_ID,
        identity=SimpleNamespace(identity_id=principal_id),
        decision=SimpleNamespace(business_role="tenant_owner"),
    )
    class Sessions:
        def get(self, *, tenant_id, interview_id, session):
            return {
                "candidate_id": candidate_id, "requisition_id": "REQ-A",
                "status": "COMPLETED", "booking": {"panel_principal_ids": ["reviewer-A"]},
            }
    class Hiring:
        def get_candidate(self, *, tenant_id, candidate_id, session):
            return SimpleNamespace(stage=CandidateStage.REFERENCE_CHECK,
                                   revision=5, requisition_id="REQ-A")
    class Requisitions:
        def get(self, *, tenant_id, requisition_id, session):
            return SimpleNamespace(status=RequisitionStatus.APPROVED)
    class Outcomes:
        def get_selection(self, **kwargs):
            return {
                "authority_basis": "CANONICAL_FOUNDER_FIRST_HIRE",
                "selector_principal_id": principal_id,
            }
        def panel(self, **kwargs):
            return [{"recommendation": "ADVANCE"}]
        def decide(self, **kwargs):
            assert kwargs["idempotency_key"] == "founder-first-hire-original-key"
            assert kwargs["authority_basis"] == "CANONICAL_FOUNDER_FIRST_HIRE"
            return {"decision_id": "ISD-ORIGINAL", "status": "APPROVED"}
    monkeypatch.setattr(route, "_require_canonical_founder_designation",
                        lambda **kwargs: None)
    monkeypatch.setattr(route, "_outcomes", lambda: Outcomes())
    monkeypatch.setattr(route, "get_database",
                        lambda: (_ for _ in ()).throw(AssertionError("replay must not reopen first-hire admission")))
    monkeypatch.setattr(route, "_is_first_hire",
                        lambda **kwargs: (_ for _ in ()).throw(AssertionError("replay must not consume another decision")))
    monkeypatch.setattr(route, "_source_transaction",
        lambda callback, *, mutate: callback(Sessions(), Hiring(), Requisitions(), object()))
    body = route.FounderFirstHireSelectionBody(
        expected_candidate_revision=5, decision="APPROVE",
        reason_code="Founder first-hire decision after completed panel review",
        founder_exception_acknowledged=True,
    )
    result = route.decide_founder_first_hire_selection(
        candidate_id, interview_id, body, "founder-first-hire-original-key", context,
    )
    assert result["decision_id"] == "ISD-ORIGINAL"


def test_founder_can_reject_complete_panel_with_hold_or_decline_recommendations(monkeypatch):
    """A non-advancing panel can support a reasoned rejection; it cannot support approval."""
    from tools.eos.saas.domain.headcount_requisition import WILSY_COMPANY_TENANT_ID

    interview_id = "IVS-" + "A" * 32
    candidate_id = "CND-A"
    principal_id = "founder-A"
    context = SimpleNamespace(
        tenant_id=WILSY_COMPANY_TENANT_ID,
        identity=SimpleNamespace(identity_id=principal_id),
        decision=SimpleNamespace(business_role="tenant_owner"),
    )
    class Sessions:
        def get(self, **kwargs):
            return {
                "candidate_id": candidate_id, "requisition_id": "REQ-A",
                "status": "COMPLETED",
                "booking": {"panel_principal_ids": ["reviewer-A", "reviewer-B"]},
            }
    class Hiring:
        def get_candidate(self, **kwargs):
            return SimpleNamespace(stage=CandidateStage.REFERENCE_CHECK,
                                   revision=5, requisition_id="REQ-A")
    class Requisitions:
        def get(self, **kwargs):
            return SimpleNamespace(status=RequisitionStatus.APPROVED)
    class CountSource:
        def count_documents(self, predicate, *, session):
            assert session is not None
            if predicate == {"tenantId": WILSY_COMPANY_TENANT_ID}:
                return 0
            assert predicate == {
                "tenant_id": WILSY_COMPANY_TENANT_ID,
                "authority_basis": "CANONICAL_FOUNDER_FIRST_HIRE",
            }
            return 0
    class Database:
        def get_collection(self, name):
            if name == "employees":
                return CountSource()
            if name == route.SELECTION_COLLECTION:
                return CountSource()
            raise AssertionError("unexpected collection " + name)
    class Outcomes:
        def get_selection(self, **kwargs):
            raise route.InterviewOutcomeNotFound("INTERVIEW_SELECTION_NOT_FOUND")
        def panel(self, **kwargs):
            return [
                {"recommendation": "HOLD"},
                {"recommendation": "DECLINE"},
            ]
        def decide(self, **kwargs):
            assert kwargs["decision"] == "REJECT"
            assert kwargs["authority_basis"] == "CANONICAL_FOUNDER_FIRST_HIRE"
            return {"decision": "REJECT", "authority_basis": kwargs["authority_basis"]}
    monkeypatch.setattr(route, "_require_canonical_founder_designation",
                        lambda **kwargs: None)
    monkeypatch.setattr(route, "get_database", lambda: Database())
    monkeypatch.setattr(route, "_outcomes", lambda: Outcomes())
    monkeypatch.setattr(route, "_source_transaction",
        lambda callback, *, mutate: callback(Sessions(), Hiring(), Requisitions(), object()))
    body = route.FounderFirstHireSelectionBody(
        expected_candidate_revision=5, decision="REJECT",
        reason_code="Founder rejects after complete panel evidence review",
        founder_exception_acknowledged=True,
    )
    result = route.decide_founder_first_hire_selection(
        candidate_id, interview_id, body, "founder-first-hire-rejection", context,
    )
    assert result["decision"] == "REJECT"


def test_founder_first_hire_selection_rejects_customer_owner_and_unacknowledged_override():
    """The exception is canonical-WILSY-only and requires explicit acknowledgement."""
    from tools.eos.saas.domain.headcount_requisition import WILSY_COMPANY_TENANT_ID
    invalid_context = SimpleNamespace(
        tenant_id="customer-tenant",
        identity=SimpleNamespace(identity_id="owner-A"),
        decision=SimpleNamespace(business_role="tenant_owner"),
    )
    body = route.FounderFirstHireSelectionBody(
        expected_candidate_revision=5, decision="APPROVE",
        reason_code="Reasoned Founder selection after evidence review",
        founder_exception_acknowledged=True,
    )
    with pytest.raises(HTTPException) as denied:
        route.decide_founder_first_hire_selection(
            "CND-A", "IVS-" + "A" * 32, body, "founder-first-hire-5", invalid_context,
        )
    assert denied.value.status_code == 403
    with pytest.raises(Exception):
        route.FounderFirstHireSelectionBody(
            expected_candidate_revision=5, decision="APPROVE",
            reason_code="Reasoned Founder selection after evidence review",
            founder_exception_acknowledged=False,
        )


def test_founder_first_hire_route_uses_canonical_headcount_decision_iam():
    """Founder first-hire selection is a separate canonical-WILSY authority path."""
    from fastapi.routing import APIRoute
    from tools.eos.api.headcount_requisition_router import _DECIDE
    routes = [
        item for item in route.router.routes
        if isinstance(item, APIRoute)
        and item.path.endswith("/founder-selection")
        and "POST" in item.methods
    ]
    assert len(routes) == 1
    dependencies = [item.call for item in routes[0].dependant.dependencies]
    assert route._FOUNDER_FIRST_HIRE in dependencies
    assert _DECIDE.platform_employer_permission_id == (
        route._FOUNDER_FIRST_HIRE.platform_employer_permission_id
    )
    assert route._FOUNDER_FIRST_HIRE.platform_employer_permission_id == (
        "platform_employer:headcount_requisition:decide"
    )
    assert route._SELECTION_DECIDE not in dependencies


# ARTIFACT: tests/unit/test_hr19_interview_http.py
# VERSION: v1.19.0-FOUNDER-REJECTION-PANEL-SEMANTICS
# AUTHORITY BOUNDARY: Post-IAM business logic only; live identity separate.
# TENANT POSTURE: Exact tenant, candidate and revision source predicates.
# FAIL-CLOSED POSTURE: Missing scorecard and foreign panel reject without mutation.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
