# WILSY OS governed hosted execution

TITLE: WILSY OS Governed Hosted Execution Operations
VERSION: v1.0.0-GOVERNED-EXECUTION-RUNBOOK
AUTHORITY: EOS Engineering and independent repository administration.
EPITOME: Enroll exact tenant-owned workflow targets and operate safely without conflating provider runs and release health.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/docs/engineering/GOVERNED-HOSTED-EXECUTION.md
COLLABORATION / OWNERSHIP: Engineering, Projects, repository administrators and infrastructure owners.
CERTIFICATION / UPDATE DATE: 2026-12-14
CHANGELOG: v1.0.0-GOVERNED-EXECUTION-RUNBOOK records the real enrollment prerequisites and execution/reconciliation path.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Never commit secrets or include them in browser payloads.
TENANT BOUNDARY: Exact tenant/project/repository revision; separate provider enrollment.
AUTHORITY BOUNDARY: No production grant, deployment assertion or finance execution created by this document.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.

## Enrollment and independent certification

1. The tenant registers a REPOSITORY asset in its own project, with exact reference https://github.com/OWNER/REPOSITORY.
2. The repository administrator installs the observation GitHub App on that repository, with metadata, contents, pull requests and actions read permissions. The platform custodian obtains the immutable repository ID, installation ID and exact repository name independently.
3. A distinct execution GitHub App is installed only on repositories explicitly allowed to execute. It requires actions write and metadata, contents and pull requests read. No administration, contents write, deployments write or environment bypass permission is required by EOS.
4. Provision App IDs and private keys through the runtime secret manager (not the repository, browser, issue tracker or logs). The server environment names are WILSY_ENGINEERING_GITHUB_APP_ID, WILSY_ENGINEERING_GITHUB_APP_PRIVATE_KEY, WILSY_ENGINEERING_EXECUTION_GITHUB_APP_ID and WILSY_ENGINEERING_EXECUTION_GITHUB_APP_PRIVATE_KEY.
5. WILSY_ENGINEERING_GITHUB_BINDINGS is a JSON array of exact objects: tenant_id, project_id, record_id, revision, repository_id, installation_id, repository. WILSY_ENGINEERING_EXECUTION_INSTALLATIONS maps the decimal repository ID string to the separately verified execution App installation ID.
6. Enroll each workflow target in WILSY_ENGINEERING_GITHUB_EXECUTION_BINDINGS. Each object contains tenant_id, project_id, record_id, revision, repository_id, operation, workflow_id, workflow_path, tag, head_sha, environment, artifact_digest, scenario, hosted_execution_authorized and protected_ref_certified. The two authorization booleans must only be set after independent repository/ref and cost approval. They are not evidence on their own. Never set them just to unblock a UI.
7. Protect the lightweight tag wilsy-execution-<40-character approved commit SHA> against update and deletion, including bypass restrictions. Independently verify the workflow at that commit, its dependencies, runner type, permission set and input validation. Do not enroll workflows that can access another tenant, arbitrary user shell commands or unapproved infrastructure.
8. For DEPLOY and ROLLBACK, enroll the actual protected environment and immutable sha256 artifact digest, never a mutable image tag. Independently verify artifact provenance, the rollback artifact's previous successful deployment and the deployment workflow's destination, health probes and failure handling. Provider environment must require independent reviewers with self-review disabled and an exact enrolled tag rule. EOS rechecks the live environment rule before dispatch. It never approves or bypasses the provider review.

## Operation and evidence

CI targets accept wilsy_command_id and expected_sha inputs. SCENARIO targets also accept scenario. DEPLOY and ROLLBACK targets also accept environment and artifact_digest. Non-applicable fields are null. The repository workflow must reject a mismatched commit/ref before executing any action. For WILSY synthetic source checks, the workflow engineering-hosted-scenario.yml validates the exact tag and canonical named suite; real-Mongo and interactive preparation remain separate.

Open Engineering > selected project > Service & asset catalogue > repository > Governed workflow execution. Select a target and task. The EOS-generated exact rationale binds the enrolled target and current task fingerprint. Request independent Projects approval with cleared evidence, then select the returned exact approval. Dispatch consumes it once in a majority transaction before provider I/O.

Do not manually rerun a claimed or uncertain command. Inspect recent durable commands and reconcile the provider run ID. If no ID was received, an independent operator must examine provider evidence and confirm whether execution occurred before any new authorization. There is no automatic uncertain-state redispatch.

A completed successful workflow is provider execution evidence only. Independent artifact, deployment, health, rollback and browser acceptance remain necessary. This runbook does not enroll an App, create a protected tag, grant permissions, start a hosted job or certify a deployed environment.

ARTIFACT: docs/engineering/GOVERNED-HOSTED-EXECUTION.md
VERSION: v1.0.0-GOVERNED-EXECUTION-RUNBOOK
AUTHORITY BOUNDARY: Independent EOS and provider administration only.
TENANT POSTURE: Exact tenant/project/repository enrollment.
FAIL-CLOSED POSTURE: No execution on missing enrollment, protection or review.
FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
END OF WILSY OS SOVEREIGN ARTIFACT
