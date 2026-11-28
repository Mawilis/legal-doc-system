# WILSY OS HR03 — Organization operating UX forensic review
**Date:** 2026-11-28  
**Scope:** People > Workforce > Organization, nonproduction, PR #424  
**Status:** Research and source remediation recorded; live browser acceptance and exact-head CI pending.

## Evidence observed in founder screenshots
1. The Organization workspace displayed Business context, saved department rows, Department lifecycle, workforce linkage, historical inspector, source activity, employee assignment and observed headcount as tall sequential panels.
2. The operating labels "Verified operating-entity linkage", "Inspect a department", "Approval timings..." and "As of date" appeared as very pale gold on light gray/white backgrounds prior to targeted corrections.
3. The source-owned `DEP-INFRASTRUCTURE-OPERATIONS` record was DRAFT, revision 1, and the UI reported a fresh EOS registry readback after creation. This is **not** approval.
4. The source UI separately reported assignment access denied. This is an IAM outcome, not permission to fabricate assignments.
5. User had to scroll approximately two screens to reach secondary panels; this is a screenshot-based qualitative observation, not measured task performance.

## Primary external source research
| Reference | Evidence relevant to WILSY | Design decision |
|---|---|---|
| W3C WCAG 2.2, SC 1.4.3, https://www.w3.org/TR/wcag/#contrast-minimum | Normal text must meet >=4.5:1 contrast at AA (large text >=3:1). | Never use decorative gold for normal text on pale canvases. |
| Nielsen Norman Group, Progressive Disclosure, https://www.nngroup.com/articles/progressive-disclosure/ | Keep primary tasks visible; reveal specialized details as the user requests them. | Default-collapse governance history, reconciliation and assignment detail. |
| IBM Carbon, Accordion guidelines, https://www.carbondesignsystem.com/building-blocks/core/components/accordion/guidelines | Use disclosures to present extensive supporting material without overwhelming the initial display. | Explicit accessible expand/collapse for supplementary governance. |
| IBM Carbon, Data Table guidelines, https://www.carbondesignsystem.com/building-blocks/core/components/data-table/guidelines | Toolbars and compact actionable rows support data-focused workflows. | Retain compact department rows with native EOS submit/open actions. |
| Microsoft Fluent 2, Layout, https://fluent2.microsoft.design/layout | Spatial hierarchy and responsive design make critical content easy to find. | Prioritize source-verified department and current task over static cards. |
| Nielsen Norman Group, Complex Application Design, https://www.nngroup.com/articles/complex-application-design/ | Contextual features help users with complex application tasks. | Keep detail accessible in context rather than removing essential governance. |

These are published design guidelines, not an independent product usability study or proof of WCAG certification.

## Concrete remediation in PR #424
- `client/src/components/hr/HrDashboard.jsx`: present governed department/position rows and their EOS actions first; move Business context, lifecycle and employee assignment panels under a user-controlled **Governance and supporting evidence** disclosure. Keep observed headcount planning separately collapsed.
- `client/src/components/hr/OrganizationLifecycleWorkspace.jsx`: add an explicit `asOfDateLabel` styling target.
- `client/src/components/hr/OrganizationLifecycleWorkspace.module.css`: force dark, legible `#142b49` text on As-of-date label, including webkit text fill, full opacity and normal tracking.
- Existing component styles for the entity linkage notice, department inspector title and approval-source explanation remain dark navy `#193854`.
- Test updates exercise initial collapse, expand and re-collapse; source contract protects As-of-date label.

## Contrast calculation (design token, not measured browser pixels)
Using WCAG relative-luminance calculation for foreground `#142b49`:
- `#ffffff`: **14.27:1**
- `#f7f9fd`: **13.54:1**
- `#f5f8fc`: **13.40:1**

These calculated CSS token pairings exceed the WCAG 2.2 normal-text 4.5:1 minimum. They do **not** certify all rendered text, hover states, typography, or the overall product.

## Unchanged authority and risk boundaries
- No mutation of EOS tenant scope, authorization, maker/checker independence, approvals, idempotency, or assignment grants.
- Hidden panels are available on request; hiding does not infer verified zero or suppress denied source truth when the panel is opened.
- No fabricated headcount, organization approvals, entity linkage, or employee records.

## Pending independent acceptance gates
1. Exact-head Vite/React build and targeted PeopleOverviewRuntime and HR Organization contract tests.
2. Browser visual inspection at desktop 1440px and mobile 390px with the existing authenticated HR Director session.
3. Verify no pale-gold text remains in the Organization operational labels, especially the As-of-date field.
4. Confirm the saved draft and the Submit for approval action are visible without opening supporting governance panels.
5. Expand Governance and supporting evidence; check that source failures/denials display faithfully.
6. Confirm create/submit commands still require exact-tenant authenticated EOS readback.
7. Keep PR #424 draft and production blocked until these gates pass.

## Evidence limits
Repository source updates and research references are verified. Local port 5173 browser pixels, running EOS status, real user task time and accessibility audit tools are **not** accessible from the GitHub connector; do not claim those have passed.


## 2026-11-28 addendum — Founder approval governance and browser acceptance
**Observed EOS status:** Infrastructure & Operations department SUBMITTED, revision 2 (not APPROVED). Canonical WILSY technology business activity SUBMITTED, revision 2 (not APPROVED). Current HR Director capacity is the maker; changing the browser capacity alone does not make a distinct principal.

**Research**
- NIST SP 800-53 Rev. 5 AC-5 (https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-53r5.pdf): separation of duties should be defined and enforced as an organizational control. This does not demand that every business record requires two persons universally.
- COSO Internal Control guidance for smaller businesses (https://www.icjce.es/images/pdfs/TECNICA/C03%20-%20AICPA/C311%20-%20Estudios%20y%20Varios/COSO%20-%20ED%20re%20IC%20Guidance%20-%20Oct%202005.pdf): smaller entities may need compensating controls when staffing limits full segregation; controls must be evaluated against residual risk.
- NIST definition of compensating controls (https://csrc.nist.gov/glossary/term/compensating_controls): comparable protection in lieu of baseline controls; reason and residual risk should be documented.

**Source implementation:** `tools/eos/api/hr_organization_founder_decision_policy.py` permits an exact canonical-WILSY owner-maker decision only when the currently selected authenticated business role is `tenant_owner`, the separate EOS `organization:decide` permission has already been admitted, the decision is APPROVE, the operator explicitly acknowledges the exception and supplies at least 20 characters of reasoning. Other tenants and capacities remain fail-closed. The decision authority basis is saved in the majority-consistent source transaction, while existing idempotency events record the command payload and response. Identical narrow policy applied to department/position and business-activity proposals.

**Eligibility only:** `tenant_owner` is now eligible for the canonical platform-employer Organization read and decision operations. Eligibility is not an IAM grant. No new permission assignments were created.

**Additional certification gates:**
1. Verify exact-head tests and build.
2. Confirm Founder selects a fresh, authorized `tenant_owner` capacity through the normal session flow.
3. Confirm exact-owner `platform_employer:organization:read` and `platform_employer:organization:decide` IAM grants are actually assigned and current. If not, authorized IAM assignment is a separate prerequisite, never silently inferred.
4. Confirm the acknowledged Founder decision writes `decision_authority_basis=WILSY_CANONICAL_OWNER_COMPENSATING_REVIEW_V1` plus reason and revision event, and readback reports APPROVED.
5. Do the same independently for business-activity proposal, including current approved activity source.
6. Confirm maker self-approval is refused as HR Director/Manager, for other tenants, for absent acknowledgement and for invalid reasoning.
7. Do not mark approved until both actual live authenticated decision journeys and refreshed database-backed readbacks pass.

**Remaining risk:** Concentration of decisions in a Founder can increase management override risk. The narrow exception does not extend to payroll, employment admission, financial execution, cross-tenant operations or paying-tenant defaults. Compliance sign-off and independent governance review remain needed before production rollout.
