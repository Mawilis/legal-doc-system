/**
 * TITLE: WILSY OS Governed Position Reference Search
 * VERSION: v1.1.2-EXACT-POSITION-MATCH
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Deterministic, bounded job-title suggestions and collision-checked draft
 *          identifier proposals for the HR Organization position creation flow.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/organizationPositionCatalog.js
 * COLLABORATION / OWNERSHIP: HrDashboard.jsx, EOS HR Organization command API;
 *                            external ESCO/SOC mappings require future governed imports.
 * CERTIFICATION / UPDATE DATE: 2026-11-29
 * CHANGELOG: v1.1.2-EXACT-POSITION-MATCH resolves a unique case-insensitive exact reference without auto-selecting aliases or partial matches; EOS authority is unchanged.
 * CHANGELOG: v1.1.1-SENIOR-ARCHITECT-REFERENCE adds the missing Senior Architect reference title without creating EOS positions, headcount authority, employment, corporate designation, or IAM grants.
 * CHANGELOG: v1.1.0-HR05-PRODUCT-ALIGNED-POSITION-REFERENCES declares job-title reference groups across the eight canonical EOS product identities, without implying tenant subscription, approved job profiles, employment or IAM.
 * CHANGELOG: v1.0.0-HR04-SEARCHABLE-POSITION-REFERENCES introduces searchable, local
 *            reference titles including executive and architecture offices, distinguishes
 *            reference vocabulary from approved company jobs, and suggests identifiers
 *            without changing EOS source authority.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
 * SECURITY / PRIVACY POSTURE: No personal data, external requests, credentials or payments.
 * TENANT BOUNDARY: Reference titles are tenant-neutral; collisions are checked only
 *                  against the caller's freshly verified EOS same-tenant registry.
 * AUTHORITY BOUNDARY: Suggestions are NOT a certified occupational classification,
 *                     approved position, corporate appointment, staffing admission or IAM grant.
 * FINANCIAL AUTHORITY BOUNDARY: No financial execution; Kennel EOS exclusively.
 */

export const POSITION_REFERENCE_VERSION = 'WILSY-POSITION-REFERENCE/2026-11-29.2';

const EXECUTIVE_AND_ARCHITECTURE_REFERENCES = Object.freeze([
  'Founder & Chief Executive Officer',
  'Managing Director',
  'Executive Director',
  'Non-Executive Director',
  'Board Chairperson',
  'Company Secretary',
  'Chief Executive Officer',
  'Chief Financial Officer',
  'Chief Operating Officer',
  'Chief Technology Officer',
  'Chief Information Officer',
  'Chief Information Security Officer',
  'Chief People Officer',
  'Chief Product Officer',
  'Chief Legal Officer',
  'Chief Risk Officer',
  'Chief Compliance Officer',
  'HR Director',
  'Finance Director',
  'Operations Director',
  'Technical Director',
  'Senior Architect',
  'Enterprise Architect',
  'Systems Architect',
  'Solution Architect',
  'Software Architect',
  'Platform Architect',
  'Business Architect',
  'Head of Engineering',
  'Head of People',
  'Head of Finance',
]);


/**
 * Optional functional-role vocabulary for the exact product IDs in
 * Python EOS TenantProductId. These are not sold entitlements and do not
 * create formal job families, occupational classifications or posts.
 */
export const WILSY_PRODUCT_POSITION_REFERENCES = Object.freeze([
  {id:'LEGAL_OPERATIONS',titles:['Legal Operations Director','Managing Partner','Legal Practice Manager','Legal Counsel','Litigation Manager','Conveyancer','Paralegal','Matter Manager','Legal Compliance Officer','Legal Secretary','Legal Researcher']},
  {id:'BILLING',titles:['Chief Financial Officer','Finance Director','Head of Billing','Billing Manager','Revenue Operations Manager','Accounts Receivable Specialist','Credit Controller','Invoice Specialist','Finance Manager','Financial Controller','Bookkeeper']},
  {id:'CRM',titles:['Chief Revenue Officer','Sales Director','Sales Operations Manager','Account Executive','Account Manager','Customer Success Manager','Business Development Manager','Marketing Manager','CRM Administrator','Customer Relations Officer']},
  {id:'POS',titles:['Retail Operations Manager','Store Manager','Cashier','POS Operator','Inventory Controller','Returns Specialist','Branch Manager','Merchandising Manager','Retail Sales Associate','Stock Controller']},
  {id:'HR',titles:['Chief People Officer','HR Director','HR Manager','Human Resources Business Partner','Talent Acquisition Specialist','Employee Relations Manager','Payroll Administrator','Workforce Planning Analyst','Learning & Development Manager','HR Generalist']},
  {id:'OPERATIONS',titles:['Chief Operating Officer','Operations Director','Operations Manager','Procurement Manager','Supply Chain Manager','Logistics Coordinator','Quality Assurance Manager','Business Continuity Manager','Facilities Manager','Workshop Manager','Service Delivery Manager']},
  {id:'INTELLIGENCE',titles:['Chief Data Officer','Business Intelligence Analyst','Data Analyst','Analytics Engineer','Data Governance Manager','Intelligence Analyst','Research Analyst','Reporting Analyst','Data Engineer','Decision Support Specialist']},
  {id:'PROJECTS',titles:['PMO Director','Programme Manager','Project Manager','Project Coordinator','Portfolio Manager','Delivery Manager','Change Manager','Project Controls Analyst','Implementation Specialist','Scrum Master']},
]);

export function getProductPositionReferenceTitles(productId='ALL') {
  if (productId==='ALL') return [...new Set(
    WILSY_PRODUCT_POSITION_REFERENCES.flatMap(group=>group.titles)
  )];
  const product=WILSY_PRODUCT_POSITION_REFERENCES.find(group=>group.id===productId);
  return product ? [...product.titles] : [];
}

const ALIASES = Object.freeze({
  'Founder & Chief Executive Officer': ['founder', 'owner ceo', 'founder ceo', 'founding director'],
  'Chief Executive Officer': ['ceo', 'chief executive'],
  'Chief Financial Officer': ['cfo', 'finance chief'],
  'Chief Technology Officer': ['cto', 'technology chief'],
  'Chief Operating Officer': ['coo'],
  'Chief Information Officer': ['cio'],
  'Chief Information Security Officer': ['ciso'],
  'Chief People Officer': ['cpo people', 'hr executive'],
  'Chief Product Officer': ['cpo product'],
  'Managing Director': ['md', 'executive manager'],
  'Board Chairperson': ['chair', 'board chair'],
  'Company Secretary': ['corporate secretary'],
  'Systems Architect': ['system architect', 'systems designer'],
  'Enterprise Architect': ['enterprise systems architect'],
  'HR Director': ['human resources director'],
});

export const CORPORATE_OFFICE_TITLES = Object.freeze([
  'Founder & Chief Executive Officer', 'Managing Director', 'Executive Director',
  'Non-Executive Director', 'Board Chairperson', 'Company Secretary',
  'Chief Executive Officer', 'Chief Financial Officer', 'Chief Operating Officer',
  'Chief Technology Officer', 'Chief Information Officer',
  'Chief Information Security Officer', 'Chief People Officer',
  'Chief Product Officer', 'Chief Legal Officer', 'Chief Risk Officer',
  'Chief Compliance Officer', 'HR Director', 'Finance Director',
  'Operations Director', 'Technical Director',
]);

const normalize = value => String(value || '').normalize('NFKC').trim().toLocaleLowerCase('en');

/**
 * getPositionReferenceSuggestions
 * A bounded search over explicitly authored, tenant-neutral reference titles.
 * Reference results never assert that the company adopted a position.
 * An empty query shows commonly selected executive and sector-independent roles.
 * No external or server lookup is performed; EOS still validates all commands.
 */
export function getPositionReferenceSuggestions(query, baseTitles = [], limit = 18) {
  const titles = [...new Set([...EXECUTIVE_AND_ARCHITECTURE_REFERENCES, ...baseTitles]
    .filter(value => typeof value === 'string' && value.trim().length > 1)
    .map(value => value.trim()))];
  const needle = normalize(query);
  const matched = titles.map(title => {
    const normalized = normalize(title);
    const alt = (ALIASES[title] || []).map(normalize);
    const matches = !needle || normalized.includes(needle) || alt.some(value => value.includes(needle));
    const score = normalized === needle ? 0 : normalized.startsWith(needle) ? 1
      : alt.some(value => value === needle) ? 2 : normalized.includes(needle) ? 3 : 4;
    return { title, matches, score, office: CORPORATE_OFFICE_TITLES.includes(title) };
  }).filter(item => item.matches).sort((a,b) => a.score - b.score || a.title.localeCompare(b.title));
  const bounded = Number.isSafeInteger(limit) ? Math.max(1,Math.min(40,limit)) : 18;
  return matched.slice(0,bounded).map(({title,office}) => Object.freeze({
    title, classification: office ? 'CORPORATE_OFFICE_REFERENCE' : 'OCCUPATIONAL_TITLE_REFERENCE',
    reference_version: POSITION_REFERENCE_VERSION,
  }));
}

/**
 * Resolve only an unambiguous full-title match. Partial or alias results
 * remain selectable and never silently replace a user's authored title.
 */
export function getExactPositionReferenceMatch(query, baseTitles = []) {
  const needle = normalize(query);
  if (!needle) return null;
  const matches = getPositionReferenceSuggestions(query, baseTitles, 40)
    .filter(item => normalize(item.title) === needle);
  return matches.length === 1 ? matches[0] : null;
}

/**
 * suggestPositionDraftCode
 * Generate a human-readable draft code without claiming reservation or uniqueness.
 * Exact same-tenant EOS records are checked for visible collisions. EOS alone
 * atomically enforces identity availability when saving the proposal.
 */
export function suggestPositionDraftCode(title, verifiedSameTenantRecords = []) {
  if (typeof title !== 'string' || !title.trim()) return '';
  const slug = title.normalize('NFKD').replace(/[^A-Za-z0-9]+/g,'-')
    .replace(/^-+|-+$/g,'').toUpperCase().slice(0,105);
  if (!slug) return '';
  const existing = new Set((Array.isArray(verifiedSameTenantRecords) ? verifiedSameTenantRecords : [])
    .map(item => typeof item?.record_id === 'string' ? item.record_id.toUpperCase() : ''));
  const prefix = 'POS-' + slug;
  if (!existing.has(prefix)) return prefix;
  for (let i = 2; i <= 999; i += 1) {
    const suffix = '-' + i;
    const proposal = prefix.slice(0,120-suffix.length) + suffix;
    if (!existing.has(proposal)) return proposal;
  }
  return '';
}

/*
 * ARTIFACT: organizationPositionCatalog.js
 * VERSION: v1.1.2-EXACT-POSITION-MATCH
 * AUTHORITY BOUNDARY: Read-only, local reference titles; no position, employment or IAM grants.
 * TENANT POSTURE: Only caller-supplied same-tenant verified records may inform draft code proposals.
 * FAIL-CLOSED POSTURE: EOS create command independently validates all draft fields and uniqueness.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
