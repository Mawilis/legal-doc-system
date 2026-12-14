# WILSY OS Engineering and HR Forensic Acceptance Certificate

TITLE: P0 Engineering Workspace, Department Designation and HR Evidence Custody
VERSION: v1.0.0-20261214
AUTHORITY: WILSY OS Core Governance
EPITOME: Source-backed evidence record for the governed Engineering workspace,
         tenant-scoped department designation, ordinary employee Projects work,
         and encrypted HR candidate-evidence custody implemented on 2026-12-14.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/docs/engineering/ENGINEERING-HR-FORENSIC-ACCEPTANCE-20261214.md
COLLABORATION / OWNERSHIP: Wilsy Core Engineering; EOS remains the authority.
CERTIFICATION / UPDATE DATE: 2026-12-14
CHANGELOG: v1.0.0-20261214 records the bounded implementation, disposable
           tenant/browser proof, real-Mongo custody proof and remaining live gates.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
SECURITY / PRIVACY POSTURE: Tenant-scoped, fail-closed, encrypted-at-rest
                            candidate evidence; no provider credentials or
                            applicant bytes are emitted in diagnostic evidence.
TENANT BOUNDARY: Synthetic certification tenant only; Wilsy Founder designation
                 remains an explicit live action and was not inferred by name.
AUTHORITY BOUNDARY: Browser/UI projections never grant IAM, department status,
                    employment, screening approval or provider execution.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively; no payment or settlement
                               command was issued by this initiative.

## Scope and source truth

The canonical department registry remains the single source for department ID,
name, revision and lifecycle status. Engineering is an audited association
between that registry and an operating workspace; it is independent of
`PLATFORM_BUILD`, `OPERATING` and `UNCLASSIFIED` work-purpose classification.
The configuration surface presents source-verified department names and submits
exact tenant-scoped IDs, current revisions and active-lifecycle checks. Multiple
departments are supported. Cross-tenant IDs, stale revisions and unauthorized
changes are rejected by EOS.

No active Wilsy department was authorized as Engineering from the evidence
available for this run. The implementation therefore does not hardcode a Wilsy
department. The Founder must choose the live department during authenticated
acceptance.

The restored HR company was inspected without mutation. Historical candidate
screening and evidence rows were absent from that restored source; this
certificate does not manufacture restoration or screening truth. Disposable
paying-tenant certification creates synthetic departments, candidates and
evidence through the governed source operations only.

## Defects found and corrected

1. Late HR eligibility composition removed the canonical `tenant_employee`
   Projects participant read/contribute eligibility. The policy now restores
   only those two eligibility facts; actual Projects IAM, entitlement,
   membership and participant records remain independent conjuncts.
2. Headquarters Engineering task locators sent ordinary employees to the
   tenant-wide Projects list. Non-owner locators now enter the existing
   participant assigned view; owner navigation remains the ordinary owner view.
3. Candidate evidence custody had no isolated provider with durable encrypted
   bytes. The new local provider uses AES-256-GCM, a persistent private key,
   immutable manifests, exact tenant/database admission and independent digest
   readback. It has no cloud credentials and does not replace the canonical
   registry.
4. Upload uncertainty now produces structured provider errors and a bounded
   reconciliation route. Reconciliation is exact-coordinate, tenant-scoped and
   read-only; no command is replayed merely because a provider read is delayed.
5. HR evidence UI states are explicit foreground text (`VERIFIED`, `FAILED`,
   `UNCERTAIN`, `MISSING`, `DENIED`) with accessible semantic colors and safe
   retry/reconcile actions. No successful custody or screening state is inferred
   from an HTTP 200 alone.

## Relationship and connection matrix

| Dimension | Verified relationship |
|---|---|
| Direct imports/exports | EOS tenant policy feeds authorization composition; Projects attention and unified My Work feed Headquarters; HR upload router uses storage, attempt registry, orchestrator and reconciler; `hrService.js` and `HrDashboard.jsx` consume receipts. |
| HTTP surface | `GET/POST /api/projects/departments`; `POST /api/projects/{department_id}/operating-workspaces/engineering`; `GET /api/my-work`; `GET/POST /api/projects/{project_id}/my-project/tasks/{task_id}/transition`; HR evidence upload/read/reconcile routes under `/api/hr/hiring/candidates/{candidate_id}/evidence`; browser client paths omit duplicate `/api` because the Axios base URL already contains it. |
| Models/collections | Canonical Projects department, designation, project, participant, task and event registries; HR candidate/evidence metadata, upload-attempt and audit collections; isolated binary provider stores encrypted parts/manifests separately and never becomes business truth. |
| Metrics/telemetry | Existing source-owned task and upload/audit metrics remain after successful persistence; provider failures use bounded structured codes; debug/latency output remains opt-in. |
| Shared crypto | SHA3-512 for evidence fingerprints/certification digests; AES-256-GCM for isolated binary parts and encrypted intent/manifest; deterministic canonical payloads; no claim exceeds readback evidence. |
| Config/env | Synthetic browser uses an explicit disposable replica set and private isolated evidence directory; isolated provider requires exact tenant/database/key admission; no cloud provider credentials are accepted in isolated mode. |
| UI/hooks | `WilsyHeadquartersWorkspace` → `TenantEngineeringWork` / assigned Projects; `HrDashboard` → `hrService`; `FounderHrEngineeringTests` → bounded Engineering source diagnostics; client tests cover route prefix and status semantics. |
| Latency-sensitive chains | Department command: authorize → transaction commit → source readback → response. Evidence upload: validate → provider persist → registry/audit persist → receipt; reconcile is read-only and never substitutes for a missing durable receipt. |

## Disposable certification evidence

- Real-Mongo candidate-evidence custody: **5 passed**, 73 warnings, including
  registry, authenticated AWS-protocol and isolated-local upload, and durable
  reconciliation integration tests. The run used a disposable writable
  replica-set database and was not production certification.
- Policy, authorization, My Work and Projects regression suite: **255 passed**.
- Focused client suites: **49 passed** across Engineering tests, hiring
  application workspace and tenant Engineering work.
- Authenticated disposable browser: **10 passed** across 1440px/390px,
  day/night, HR Manager/Director, cross-tenant denial and ordinary employee
  personally-assigned task execution.
- Restart/readback browser: **2 passed**. The same registered document bytes,
  digest and Screening-stage source state survived owned EOS/Vite restart for
  both HR roles.
- Browser durable fixture verification: `scope=engineering status=verified`;
  the UUID-scoped synthetic database was removed after the run.
- Historical checkpoint digest evidence is intentionally unresolved: the
  recorded source checkpoint was `39ff09a7e8aa88de0330bc540a7cf6f83efe31ec4b22986d9b793cea2cf190b5`,
  which does **not** match the historical claim
  `5a8c61be1b18ad50934978a3d4509f4ae6ab3cfd7d9c5f447424c72f1b09dbc3`.

## Residual acceptance boundaries

This certificate is a focused local/disposable proof, not a universal
production or merge certificate. Founder live browser acceptance for the real
Wilsy tenant was not completed because the in-app Browser control surface was
unavailable in this run. No real Wilsy department was designated. Canonical
production startup, deployed browser acceptance, exact-head CI completion and
restoration of absent historical candidate rows remain separate gates.

The implementation is therefore certified **9/10 for this bounded artifact**:
all exercised P0 runtime and tenant-isolation gates passed, while live Founder,
production and exact-head CI gates remain explicitly open.

<!-- ARTIFACT: ENGINEERING-HR-FORENSIC-ACCEPTANCE-20261214.md
VERSION: v1.0.0-20261214
AUTHORITY BOUNDARY: Evidence summary cannot grant IAM or invent source truth.
TENANT POSTURE: Synthetic tenant evidence only; Wilsy designation is pending Founder action.
FAIL-CLOSED POSTURE: Unverified live, production and historical claims remain open.
FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
END OF WILSY OS SOVEREIGN ARTIFACT -->
