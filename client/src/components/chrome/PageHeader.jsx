/**
 * TITLE: WILSY OS Shared Page Header
 * VERSION: v1.1.0-SINGULAR-ACTION-SLOT
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Single page-header primitive with explicit inverse/light surface semantics and tenant-overridable foreground/background tokens.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/chrome/PageHeader.jsx
 * COLLABORATION / OWNERSHIP: All WILSY OS client modules, tenant theme runtime and accessibility certification.
 * CERTIFICATION / UPDATE DATE: 2026-12-27
 * CHANGELOG: v1.1.0-SINGULAR-ACTION-SLOT adds the governed singular action slot while preserving legacy actions, description, surface and custom-children callers; it grants no business authority.
 * CHANGELOG: v1.0.0-SURFACE-CONTRACT centralizes page-header surface selection, title semantics and accessible content slots; it grants no business authority.
 * COMPLIANCE: WCAG 2.2 AA; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
 * SECURITY / PRIVACY POSTURE: Presentation-only; no network access, persistence, identity resolution or state mutation.
 * TENANT BOUNDARY: Theme tokens may be overridden by the active tenant theme; no tenant identity is inferred.
 * AUTHORITY BOUNDARY: Presentation only; source systems retain all business and permission authority.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import React from 'react';
import './PageHeader.css';

/**
 * Renders the shared WILSY OS page header.
 * @param {object} props Header title, surface variant, optional standard slots or custom layout children.
 * @returns {JSX.Element} Accessible page-header landmark with explicit surface semantics.
 * @authority Presentation only; no route, permission or business command authority.
 * @tenant Tenant theme variables may override semantic surface tokens without changing tenant scope.
 * @financial Kennel EOS remains the exclusive financial execution authority.
 */
export default function PageHeader({
  title,
  surface = 'inverse',
  className = '',
  eyebrow,
  description,
  meta,
  action,
  actions,
  children,
  ...restProps
}) {
  const resolvedSurface = surface === 'light' ? 'light' : 'inverse';
  const customContent = React.Children.count(children) > 0;
  const resolvedAction = action ?? actions;

  return (
    <header
      {...restProps}
      className={['wilsy-page-header', `wilsy-page-header--${resolvedSurface}`, className].filter(Boolean).join(' ')}
      data-wilsy-page-header="true"
      data-wilsy-surface={resolvedSurface}
      aria-label={title ? `${title} page header` : undefined}
    >
      {customContent ? children : (
        <>
          <div className="wilsy-page-header__identity">
            {eyebrow && <p className="wilsy-page-header__eyebrow">{eyebrow}</p>}
            <h1 className="wilsy-page-header__title">{title}</h1>
            {description && <p className="wilsy-page-header__description">{description}</p>}
          </div>
          {(meta || resolvedAction) && (
            <div className="wilsy-page-header__actions">
              {meta}
              {resolvedAction}
            </div>
          )}
        </>
      )}
    </header>
  );
}

/*
 * ARTIFACT: PageHeader.jsx
 * VERSION: v1.1.0-SINGULAR-ACTION-SLOT
 * AUTHORITY BOUNDARY: Presentation only; no business, identity or permission authority.
 * TENANT POSTURE: Tenant theme overrides are visual only and cannot alter scope.
 * FAIL-CLOSED POSTURE: Invalid surface variants resolve to the governed inverse default.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
