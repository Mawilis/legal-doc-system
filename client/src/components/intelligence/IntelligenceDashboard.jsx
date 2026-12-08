/**
 * TITLE: WILSY OS Intelligence Source-Owned Dashboard Entry
 * VERSION: v1.1.0-P0-EMBEDDED-HEADQUARTERS-EXECUTION
 * AUTHORITY: EOS Intelligence module source and exact tenant/actor admission.
 * EPITOME: Shares one authorized Intelligence operating surface between direct module navigation and Headquarters.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/intelligence/IntelligenceDashboard.jsx
 * COLLABORATION / OWNERSHIP: TenantModuleWorkspace, Headquarters and unified My Work.
 * CERTIFICATION / UPDATE DATE: 2026-12-04
 * CHANGELOG: v1.1.0-P0-EMBEDDED-HEADQUARTERS-EXECUTION forwards only presentation embedding without changing source lifecycle or permission.
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No browser-created work or assumed authority.
 * TENANT BOUNDARY: EOS-derived module scope is unchanged.
 * AUTHORITY BOUNDARY: Intelligence commands remain in TenantModuleWorkspace and EOS.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import React from 'react';
import TenantModuleWorkspace from '../os/TenantModuleWorkspace.jsx';

export default function IntelligenceDashboard({ embedded = false }) {
  return <TenantModuleWorkspace moduleId="INTELLIGENCE" embedded={embedded === true} />;
}

/*
 * ARTIFACT: client/src/components/intelligence/IntelligenceDashboard.jsx
 * VERSION: v1.1.0-P0-EMBEDDED-HEADQUARTERS-EXECUTION
 * AUTHORITY BOUNDARY: Presentation composition only; EOS independent source IAM.
 * TENANT POSTURE: No synthetic tenant context.
 * FAIL-CLOSED POSTURE: Module source guards stay unchanged.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
