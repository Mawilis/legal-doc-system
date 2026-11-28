/**
 * TITLE: WILSY OS Sovereign Node Registry Component Certificate
 * VERSION: v1.0.0-SOVEREIGN-REGISTRY-TEST-INTEGRITY
 * AUTHORITY: WILSY OS test source, UI rendering assertions only.
 * EPITOME: Certifies the existing registry widget's basic headings and controls.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/src/components/Sovereign_Node_Registry.test.jsx
 * COLLABORATION / OWNERSHIP: Sovereign Node Registry and repository integrity.
 * CERTIFICATION / UPDATE DATE: 2026-11-28
 * CHANGELOG: v1.0.0-SOVEREIGN-REGISTRY-TEST-INTEGRITY records institutional metadata; no test behavior changes.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
 * SECURITY / PRIVACY POSTURE: Static test fixture without live credentials.
 * TENANT BOUNDARY: Test does not establish or alter tenant authorization.
 * AUTHORITY BOUNDARY: Rendering cannot grant IAM or registry mutation authority.
 * FINANCIAL AUTHORITY BOUNDARY: No settlement or financial execution.
 */
import { render, screen } from '@testing-library/react';
import Sovereign_Node_Registry from './Sovereign_Node_Registry';
import { TenantProvider } from '../context/TenantContext';

describe('Sovereign_Node_Registry', () => {
  it('renders the component with the correct text', () => {
    render(
      <TenantProvider>
        <Sovereign_Node_Registry />
      </TenantProvider>
    );
    expect(screen.getByText(/SHA512/i)).toBeInTheDocument();
    expect(screen.getByPlaceholderText(/QUERY REGISTRY.../i)).toBeInTheDocument();
  });

  it('renders the component with the correct accessibility tags', () => {
    render(
      <TenantProvider>
        <Sovereign_Node_Registry />
      </TenantProvider>
    );
    expect(screen.getByRole('heading', { name: /Sovereign Node Registry/i })).toBeInTheDocument();
  });

  it('renders the component with the correct placeholder strings', () => {
    render(
      <TenantProvider>
        <Sovereign_Node_Registry />
      </TenantProvider>
    );
    expect(screen.getByPlaceholderText(/QUERY REGISTRY.../i)).toBeInTheDocument();
  });
});

/*
 * ARTIFACT: src/components/Sovereign_Node_Registry.test.jsx
 * VERSION: v1.0.0-SOVEREIGN-REGISTRY-TEST-INTEGRITY
 * AUTHORITY BOUNDARY: Read-only UI test assertions; no permissions granted.
 * TENANT POSTURE: No live tenant state or access elevation.
 * FAIL-CLOSED POSTURE: Test failures do not change source authority.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
