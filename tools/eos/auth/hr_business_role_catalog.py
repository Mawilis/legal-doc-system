"""TITLE: WILSY OS sovereign HR business-role vocabulary.
VERSION: v1.1.0-HR18-SEPARATE-FINANCE-CONTROLLER-ROLE
AUTHORITY: WILSY OS Core Governance; vocabulary-only, not an IAM grant.
EPITOME: Non-authorizing HR role families, including a distinct offer Finance controller.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/auth/hr_business_role_catalog.py
COLLABORATION / OWNERSHIP: Consumed by tenant business-role eligibility policy.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.1.0-HR18-SEPARATE-FINANCE-CONTROLLER-ROLE introduces a dedicated
           offer Finance controller business capacity without assigning anyone.
HISTORICAL CHANGELOG: v1.0.0-P0-C12E4B2-HR-BUSINESS-ROLE-CATALOG defines
                     immutable HR business-role vocabulary.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: No employees, principals, token or delegation records.
TENANT BOUNDARY: Eligibility remains exact-tenant and independently resolved.
AUTHORITY BOUNDARY: Job title, family membership and role names confer no IAM.
FINANCIAL AUTHORITY BOUNDARY: No financial execution; Kennel EOS exclusively.
"""


from __future__ import annotations

from types import MappingProxyType
from typing import Final


VERSION: Final[str] = (
    "v1.1.0-HR18-SEPARATE-FINANCE-CONTROLLER-ROLE"
)


HR_ROLE_FAMILIES: Final = MappingProxyType({

    "EXECUTIVE_PEOPLE_LEADERSHIP": frozenset({
        "tenant_chief_people_officer",
        "tenant_chro",
        "tenant_vp_people",
        "tenant_head_of_people",
        "tenant_hr_director",
        "tenant_deputy_hr_director",
        "tenant_regional_hr_director",
        "tenant_country_hr_director",
    }),

    "CORE_HR": frozenset({
        "tenant_hr_manager",
        "tenant_hr_business_partner",
        "tenant_hr_generalist",
        "tenant_hr_specialist",
        "tenant_hr_administrator",
        "tenant_personnel_administrator",
    }),

    "EMPLOYEE_LABOUR_RELATIONS": frozenset({
        "tenant_employee_relations_director",
        "tenant_employee_relations_manager",
        "tenant_employee_relations_specialist",
        "tenant_labour_relations_manager",
        "tenant_labour_relations_specialist",
        "tenant_hr_investigator",
        "tenant_disciplinary_case_manager",
        "tenant_disciplinary_outcome_approver",
        "tenant_grievance_manager",
    }),

    "TALENT_ACQUISITION": frozenset({
        "tenant_talent_acquisition_director",
        "tenant_talent_acquisition_manager",
        "tenant_recruiter",
        "tenant_sourcer",
        "tenant_recruiting_coordinator",
        "tenant_hiring_manager",
        "tenant_interviewer",
    }),

    "ONBOARDING_OFFBOARDING_MOBILITY": frozenset({
        "tenant_onboarding_manager",
        "tenant_onboarding_coordinator",
        "tenant_offboarding_administrator",
        "tenant_global_mobility_manager",
        "tenant_global_mobility_specialist",
        "tenant_immigration_administrator",
    }),

    "PAYROLL": frozenset({
        "tenant_payroll_director",
        "tenant_payroll_manager",
        "tenant_payroll_administrator",
        "tenant_payroll_processor",
        "tenant_payroll_reviewer",
        "tenant_payroll_auditor",
    }),

    "OFFER_FINANCE_CONTROL": frozenset({
        "tenant_offer_finance_controller",
    }),

    "COMPENSATION": frozenset({
        "tenant_compensation_director",
        "tenant_compensation_manager",
        "tenant_compensation_specialist",
        "tenant_compensation_analyst",
    }),

    "BENEFITS": frozenset({
        "tenant_benefits_director",
        "tenant_benefits_manager",
        "tenant_benefits_administrator",
        "tenant_benefits_specialist",
    }),

    "TIME_ATTENDANCE_LEAVE": frozenset({
        "tenant_time_attendance_manager",
        "tenant_time_administrator",
        "tenant_attendance_administrator",
        "tenant_leave_manager",
        "tenant_leave_administrator",
        "tenant_leave_approver",
    }),

    "PERFORMANCE_TALENT_SUCCESSION": frozenset({
        "tenant_performance_director",
        "tenant_performance_manager",
        "tenant_performance_specialist",
        "tenant_talent_management_director",
        "tenant_talent_manager",
        "tenant_talent_specialist",
        "tenant_succession_planner",
        "tenant_calibration_facilitator",
    }),

    "LEARNING_DEVELOPMENT": frozenset({
        "tenant_learning_development_director",
        "tenant_learning_development_manager",
        "tenant_learning_administrator",
        "tenant_trainer",
        "tenant_instructor",
    }),

    "WORKFORCE_ORGANISATION": frozenset({
        "tenant_workforce_planning_director",
        "tenant_workforce_planning_manager",
        "tenant_workforce_analyst",
        "tenant_position_administrator",
        "tenant_organisation_design_manager",
        "tenant_organisation_design_administrator",
    }),

    "HRIS_PEOPLE_DATA": frozenset({
        "tenant_hris_director",
        "tenant_hris_manager",
        "tenant_hris_administrator",
        "tenant_hr_data_steward",
        "tenant_hr_data_analyst",
    }),

    "COMPLIANCE_PRIVACY_AUDIT": frozenset({
        "tenant_hr_compliance_director",
        "tenant_hr_compliance_manager",
        "tenant_hr_compliance_officer",
        "tenant_hr_auditor",
        "tenant_external_hr_auditor",
        "tenant_people_privacy_officer",
        "tenant_employment_compliance_specialist",
    }),

    "HEALTH_SAFETY_WELLBEING": frozenset({
        "tenant_health_safety_director",
        "tenant_health_safety_manager",
        "tenant_health_safety_officer",
        "tenant_occupational_health_administrator",
        "tenant_wellbeing_manager",
        "tenant_wellbeing_coordinator",
    }),

    "CONTINGENT_WORKFORCE": frozenset({
        "tenant_contingent_workforce_manager",
        "tenant_contractor_administrator",
    }),

    "MANAGEMENT_HIERARCHY": frozenset({
        "tenant_executive_manager",
        "tenant_department_manager",
        "tenant_line_manager",
        "tenant_team_lead",
    }),

    "EMPLOYEE_SELF_SERVICE": frozenset({
        "tenant_employee",
    }),

    "GENERAL_HR_ASSURANCE": frozenset({
        "tenant_hr_analyst",
    }),
})


ALL_HR_BUSINESS_ROLES: Final[frozenset[str]] = frozenset(
    role
    for roles in HR_ROLE_FAMILIES.values()
    for role in roles
)


EMPLOYEE_RELATION_FORMAL_WRITE_ROLE_CANDIDATES: Final[
    frozenset[str]
] = frozenset({
    "tenant_hr_director",
    "tenant_hr_manager",
    "tenant_employee_relations_director",
    "tenant_employee_relations_manager",
    "tenant_employee_relations_specialist",
})


EMPLOYEE_RELATION_REPORT_ONLY_ROLE_CANDIDATES: Final[
    frozenset[str]
] = frozenset({
    "tenant_hr_business_partner",
    "tenant_hr_generalist",
    "tenant_line_manager",
    "tenant_department_manager",
})


PAYROLL_ROLE_CANDIDATES: Final[frozenset[str]] = (
    HR_ROLE_FAMILIES["PAYROLL"]
)


PAYROLL_FINANCIAL_EXECUTION_AUTHORITY: Final[bool] = False


__all__ = [
    "VERSION",
    "HR_ROLE_FAMILIES",
    "ALL_HR_BUSINESS_ROLES",
    "EMPLOYEE_RELATION_FORMAL_WRITE_ROLE_CANDIDATES",
    "EMPLOYEE_RELATION_REPORT_ONLY_ROLE_CANDIDATES",
    "PAYROLL_ROLE_CANDIDATES",
    "PAYROLL_FINANCIAL_EXECUTION_AUTHORITY",
]

# ARTIFACT: tools/eos/auth/hr_business_role_catalog.py
# VERSION: v1.1.0-HR18-SEPARATE-FINANCE-CONTROLLER-ROLE
# AUTHORITY BOUNDARY: Vocabulary only; capacity is never self-authorizing.
# TENANT POSTURE: No cross-tenant privilege.
# FAIL-CLOSED POSTURE: No role assignment is created.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
