/**
 * TITLE: WILSY OS Multi-Sector Department Suggestion Catalog
 * VERSION: v2.3.0-HR05-COLLISION-SAFE-DEPARTMENT-DRAFTS
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Versioned optional department vocabulary for many business models; not canonical tenant or staffing state.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/organizationDepartmentCatalog.js
 * COLLABORATION / OWNERSHIP: WILSY OS HR Organization / Python EOS engineering
 * CERTIFICATION / UPDATE DATE: 2026-11-28
 * CHANGELOG: v2.3.0-HR05-COLLISION-SAFE-DEPARTMENT-DRAFTS proposes readable collision-checked department draft codes against the caller's verified tenant registry while leaving actual identifier uniqueness and revision admission exclusively with EOS.
 * CHANGELOG: v2.2.0-HR05-EXTENDED-ENTERPRISE-SECTORS expands optional operating-model vocabulary for mining, life sciences, banking, telecommunications, aerospace, maritime, media, food production, environmental services, healthcare systems and public safety without claiming a certified external industry taxonomy.
 * CHANGELOG: v2.1.0-HR05-EXPLICIT-BROWSE-SOURCE distinguishes industry-only, combined, and specific WILSY product-reference browsing so selectors never silently ignore the user's selected business model.
 * CHANGELOG: v2.0.0-HR05-PRODUCT-ALIGNED-ENTERPRISE-COVERAGE maps all eight EOS tenant-selectable product identities to non-authorizing department reference groups; adds Enterprise Executive/Board/Governance, worldwide cross-industry search, mixed business activity composition and collision-aware suggestions, without inferring subscription activation.
 * CHANGELOG: v1.1.0-M03-HR03-MULTISECTOR-SUGGESTION-CATALOG adds governed source, consumer and evidence contracts without expanding IAM grants.
 * COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2 technical controls.
 * SECURITY / PRIVACY POSTURE: Bounded readback and event labels; no personnel/financial secrets, no fabricated external entity verification.
 * TENANT BOUNDARY: Exact authenticated EOS tenant; no root or Owner fallback.
 * AUTHORITY BOUNDARY: EOS source grants are separately required; maker and checker cannot be the same principal.
 * FINANCIAL AUTHORITY BOUNDARY: No financial execution; Kennel EOS exclusively.
 */
export const ORGANIZATION_CATALOG_VERSION = '2026-11-29.2';

export const ORGANIZATION_BUSINESS_MODELS = Object.freeze([
  {id:'general', label:'General business', departments:['Executive Leadership','Corporate Strategy','Administration','Finance & Accounting','Human Resources','Operations','Sales & Marketing','Customer Service','Procurement','Information Technology','Risk & Compliance']},
  {id:'executive',label:'Executive, board & corporate governance',departments:['Office of the Chief Executive Officer','Executive Leadership','Office of the Board','Board Secretariat','Corporate Governance','Corporate Strategy','Group Finance & Treasury','Enterprise Risk Management','Enterprise Architecture','Group Legal & Compliance','Investor Relations','Internal Audit','Corporate Development','Business Transformation','Group People & Culture','Sustainability & ESG','Executive Administration']},
  {id:'legal', label:'Law firm & legal services', departments:['Legal Practice','Litigation','Conveyancing','Commercial Law','Legal Research','Client Intake','Trust Accounting','Compliance & Risk','Practice Operations']},
  {id:'medical', label:'Medical practice & clinic', departments:['Clinical Services','Patient Administration','Nursing','Reception & Scheduling','Pharmacy Coordination','Medical Records','Revenue Cycle','Quality & Patient Safety','Facilities']},
  {id:'dental', label:'Dental practice', departments:['Dental Clinical Services','Dental Hygiene','Patient Reception','Treatment Coordination','Sterilisation','Dental Laboratory','Billing & Collections','Practice Management']},
  {id:'veterinary',label:'Veterinary practice',departments:['Veterinary Clinical Services','Animal Nursing','Surgery','Reception & Appointments','Diagnostics','Pharmacy & Supplies','Animal Care','Practice Administration']},
  {id:'import_export',label:'Import, export & international trade',departments:['International Procurement','Customs & Trade Compliance','Freight Forwarding','Warehousing','Trade Documentation','Inventory Control','Supplier Relations','Sales & Distribution','Finance']},
  {id:'auto_parts',label:'Automotive parts & accessories',departments:['Parts Procurement','Parts Inventory','Counter Sales','Wholesale Distribution','Warehouse & Dispatch','Customer Support','Workshop Supply','Finance & Administration']},
  {id:'mechanical',label:'Vehicle workshop & maintenance',departments:['Workshop Operations','Vehicle Diagnostics','Mechanical Repairs','Service Advisory','Parts & Stores','Quality Control','Fleet Servicing','Customer Reception']},
  {id:'dealership',label:'Vehicle dealership',departments:['New Vehicle Sales','Used Vehicle Sales','Vehicle Finance & Insurance','Aftersales Service','Parts & Accessories','Vehicle Preparation','Customer Relations','Dealer Operations']},
  {id:'agriculture',label:'Agriculture & farming',departments:['Crop Production','Livestock Operations','Farm Equipment','Irrigation','Harvest & Packing','Agricultural Procurement','Storage & Distribution','Food Safety & Quality']},
  {id:'manufacturing',label:'Manufacturing & production',departments:['Production','Maintenance & Reliability','Quality Assurance','Engineering','Materials Planning','Procurement','Health & Safety','Warehousing & Logistics']},
  {id:'construction',label:'Construction & contracting',departments:['Project Delivery','Site Operations','Quantity Surveying','Engineering & Design','Procurement','Health & Safety','Plant & Equipment','Contract Administration']},
  {id:'retail',label:'Retail & commerce',departments:['Store Operations','Merchandising','Inventory Management','Customer Service','E-commerce','Supplier Purchasing','Distribution','Finance & Administration']},
  {id:'hospitality',label:'Hospitality & accommodation',departments:['Front Office','Housekeeping','Food & Beverage','Kitchen','Guest Experience','Reservations','Maintenance','Events & Banqueting']},
  {id:'education',label:'Education & training',departments:['Academic Affairs','Teaching & Learning','Student Services','Admissions','Assessment','Library & Learning Resources','Facilities','Finance & Administration']},
  {id:'technology',label:'Software & technology services',departments:['Product Management','Software Engineering','Quality Engineering','Security & Compliance','Infrastructure & Operations','Customer Success','Technical Support','Sales & Partnerships']},
  {id:'professional',label:'Consulting & professional services',departments:['Client Delivery','Advisory','Research & Insights','Business Development','Engagement Management','Quality & Compliance','People Operations','Finance']},
  {id:'financial',label:'Financial & insurance services',departments:['Client Advisory','Underwriting','Claims Operations','Credit & Risk','Compliance','Finance','Client Onboarding','Operations']},
  {id:'logistics',label:'Logistics & transport',departments:['Fleet Operations','Dispatch & Routing','Warehousing','Freight Operations','Transport Safety','Maintenance','Customer Logistics','Trade Compliance']},
  {id:'property',label:'Property & facilities',departments:['Property Management','Leasing','Facilities Maintenance','Tenant Services','Valuation','Portfolio Operations','Compliance & Safety','Finance']},
  {id:'energy',label:'Energy & utilities',departments:['Field Operations','Engineering','Asset Management','Health Safety & Environment','Grid & Distribution','Customer Operations','Procurement','Regulatory Compliance']},
  {id:'nonprofit',label:'Nonprofit & community organisation',departments:['Programme Delivery','Community Outreach','Grants & Funding','Monitoring & Evaluation','Volunteer Coordination','Safeguarding','Administration','Finance']},
  {id:'public',label:'Public & municipal services',departments:['Public Administration','Service Delivery','Community Services','Infrastructure','Public Finance','Procurement','Records Management','Governance & Compliance']},
  {id:'mining',label:'Mining & minerals',departments:['Exploration & Geology','Mine Planning','Mining Operations','Mineral Processing','Metallurgy','Environmental Rehabilitation','Mine Health & Safety','Asset Reliability','Mining Logistics']},
  {id:'life_sciences',label:'Biotechnology & pharmaceuticals',departments:['Research & Development','Clinical Trials','Regulatory Affairs','Quality Assurance','Drug Safety','Laboratory Operations','Manufacturing Science','Validation','Pharmacovigilance']},
  {id:'telecom',label:'Telecommunications',departments:['Network Engineering','Network Operations Centre','Radio Access Engineering','Field Services','Customer Provisioning','Spectrum & Regulatory Affairs','Billing & Revenue Assurance','Infrastructure Rollout']},
  {id:'banking',label:'Banking & financial technology',departments:['Banking Operations','Digital Banking','Payments Operations','Treasury','Credit Risk','Financial Crime Compliance','Customer Onboarding','Technology Operations','Internal Audit']},
  {id:'aviation',label:'Aviation & aerospace',departments:['Flight Operations','Aircraft Maintenance','Airworthiness & Safety','Ground Operations','Engineering & Design','Quality Assurance','Fleet Planning','Air Cargo']},
  {id:'maritime',label:'Maritime & shipping',departments:['Vessel Operations','Port Operations','Marine Engineering','Freight & Cargo Handling','Maritime Safety','Crewing','Fleet Maintenance','Customs & Documentation']},
  {id:'media',label:'Media, publishing & entertainment',departments:['Content Production','Editorial','Broadcast Operations','Creative Services','Production Engineering','Distribution','Audience Development','Rights & Licensing']},
  {id:'food',label:'Food, beverage & processing',departments:['Food Production','Food Safety','Quality Control','Product Development','Packaging','Cold Chain','Procurement','Distribution','Plant Maintenance']},
  {id:'environment',label:'Environmental, waste & recycling services',departments:['Waste Collection','Recycling Operations','Environmental Compliance','Treatment Operations','Fleet & Logistics','Materials Recovery','Health & Safety','Sustainability']},
  {id:'hospital',label:'Hospitals & integrated healthcare systems',departments:['Medical Services','Nursing','Clinical Governance','Emergency Services','Surgical Services','Laboratory & Diagnostics','Pharmacy','Patient Administration','Health Information Management','Facilities']},
  {id:'public_safety',label:'Public safety & emergency response',departments:['Emergency Response','Incident Command','Operations Coordination','Community Safety','Training & Readiness','Dispatch Centre','Logistics & Fleet','Risk & Compliance']},
  {id:'sports',label:'Sports, recreation & leisure',departments:['Sports Operations','Coaching','Athlete Services','Facilities & Events','Membership Services','Commercial Partnerships','Health & Performance','Finance & Administration']},
  {id:'fashion',label:'Fashion, textiles & apparel',departments:['Product Design','Sourcing & Materials','Manufacturing','Quality Assurance','Merchandising','Wholesale Sales','Retail Operations','Distribution']},
  {id:'research',label:'Research institutions & laboratories',departments:['Research Programmes','Laboratory Operations','Research Ethics','Data Management','Equipment & Facilities','Grants Administration','Knowledge Transfer','Compliance']},
]);


/**
 * Canonical static IDs copied exactly from Python EOS
 * tools/eos/saas/entitlement/product_catalogue.py TenantProductId.
 * This is NOT the subscribed/entitled product set of any specific tenant.
 * WILSY AI and Tenant Branding are governed separately as VAS authorities.
 */
export const WILSY_ORGANIZATION_PRODUCT_REFERENCE = Object.freeze([
  {id:'LEGAL_OPERATIONS',label:'Legal Operations',departments:['Legal Practice','Matter Management','Litigation','Conveyancing','Legal Compliance','Legal Research','Client Intake','Legal Evidence Management','Process Service','Trust Accounting','Legal Operations']},
  {id:'BILLING',label:'Billing',departments:['Billing Operations','Revenue Operations','Accounts Receivable','Credit Control','Invoicing','Commercial Administration','Finance & Accounting','Revenue Assurance']},
  {id:'CRM',label:'CRM',departments:['Sales','Business Development','Account Management','Customer Relationship Management','Client Success','Sales Operations','Customer Service','Marketing']},
  {id:'POS',label:'Point of Sale',departments:['Retail Operations','Store Operations','Point of Sale Operations','Merchandising','Inventory Control','Returns & Customer Service','Branch Operations','Retail Finance Administration']},
  {id:'HR',label:'Human Resources',departments:['Human Resources','Talent Acquisition','People Operations','Workforce Planning','Employee Relations','HR Compliance','Learning & Development','Compensation & Benefits','Payroll Administration']},
  {id:'OPERATIONS',label:'Operations',departments:['Operations','Service Delivery','Procurement','Supply Chain Management','Logistics','Quality Assurance','Facilities Management','Business Continuity','Health & Safety']},
  {id:'INTELLIGENCE',label:'Intelligence',departments:['Business Intelligence','Data Analytics','Decision Support','Management Reporting','Data Governance','Business Research','Enterprise Analytics','Performance Intelligence']},
  {id:'PROJECTS',label:'Projects',departments:['Project Management Office','Programme Management','Portfolio Governance','Project Delivery','Project Controls','Change Management','Implementation Services','Enterprise Transformation']},
]);

// These are general, non-certified vocabulary families intended to cover
// shared enterprise responsibilities independent of business size or sector.
export const ORGANIZATION_ENTERPRISE_FUNCTIONS = Object.freeze([
  'Office of the Chief Executive Officer','Executive Leadership','Office of the Board',
  'Board Secretariat','Corporate Governance','Corporate Strategy','Corporate Development',
  'Enterprise Architecture','Internal Audit','Investor Relations','Group Finance & Treasury',
  'Human Resources','Operations','Procurement','Legal & Compliance','Risk Management',
  'Cybersecurity','Information Technology','Data Governance','Facilities Management',
  'Business Continuity','Corporate Communications','Sustainability & ESG',
]);

/**
 * getDepartmentReferenceMatches
 * Read-only, bounded search over source-declared WILSY product function groups,
 * 24+ optional operating models and common enterprise functions.
 *
 * SCOPE = all is not an entitlement to any product or work source. A model/product
 * filter only selects suggested reference text. EOS owns each draft and approval.
 */
export function getDepartmentReferenceMatches(
  {modelId='all',productId='NONE',query='',limit=80}={},
  verifiedTenantRecords=[],
) {
  const text=String(query||'').trim().toLocaleLowerCase();
  const records=Array.isArray(verifiedTenantRecords)?verifiedTenantRecords:[];
  const existing=new Set(records.filter(row=>row?.kind==='DEPARTMENT')
    .map(row=>String(row?.name||'').trim().toLocaleLowerCase()).filter(Boolean));
  const groups=[];
  if (modelId==='all' || modelId==='executive' || modelId==='general') {
    groups.push({label:'Enterprise common functions',names:ORGANIZATION_ENTERPRISE_FUNCTIONS});
  }
  if (modelId==='all') {
    for (const model of ORGANIZATION_BUSINESS_MODELS) {
      groups.push({label:model.label,names:model.departments});
    }
  } else {
    const model=ORGANIZATION_BUSINESS_MODELS.find(item=>item.id===modelId);
    if (model) groups.push({label:model.label,names:model.departments});
  }
  // A product filter narrows to that product's function vocabulary; it does
  // not imply that the tenant holds the product subscription or access.
  const requestedProduct=WILSY_ORGANIZATION_PRODUCT_REFERENCE.find(item=>item.id===productId);
  if (requestedProduct) {
    groups.length=0;
    groups.push({label:requestedProduct.label+' · WILSY product functions',names:requestedProduct.departments});
  } else if (productId==='ALL') {
    for (const product of WILSY_ORGANIZATION_PRODUCT_REFERENCE) {
      groups.push({label:product.label+' · WILSY product functions',names:product.departments});
    }
  } else if (productId!=='NONE') {
    return [];
  }
  const found=new Map();
  for (const group of groups) {
    for (const name of group.names) {
      const key=name.trim().toLocaleLowerCase();
      if (existing.has(key)||(text&&!key.includes(text)&&!group.label.toLocaleLowerCase().includes(text)))continue;
      if (!found.has(key))found.set(key,{name,groups:[group.label]});
      else found.get(key).groups.push(group.label);
    }
  }
  const bounded=Number.isSafeInteger(limit)?Math.max(1,Math.min(250,limit)):80;
  return [...found.values()].sort((a,b)=>
    (text && a.name.toLocaleLowerCase().startsWith(text)?-1:0) -
    (text && b.name.toLocaleLowerCase().startsWith(text)?-1:0)
    || a.name.localeCompare(b.name)
  ).slice(0,bounded).map(item=>Object.freeze({
    name:item.name, sources:Object.freeze([...new Set(item.groups)]),
    reference_version:ORGANIZATION_CATALOG_VERSION,
  }));
}

/**
 * A suggested code is not a reservation. Preserve source revision/uniqueness
 * validation in Python EOS even when the visible same-tenant registry has no
 * collision. Callers must never pass a mixed-tenant or unverified source list.
 */
export function suggestDepartmentDraftCode(title, verifiedSameTenantRecords=[]) {
  if (typeof title!=='string'||!title.trim())return '';
  const slug=title.normalize('NFKD').replace(/[^A-Za-z0-9]+/g,'-')
    .replace(/^-+|-+$/g,'').toUpperCase().slice(0,105);
  if(!slug)return '';
  const existing=new Set((Array.isArray(verifiedSameTenantRecords)?verifiedSameTenantRecords:[])
    .map(item=>typeof item?.record_id==='string'?item.record_id.toUpperCase():''));
  const prefix='DEP-'+slug;
  if(!existing.has(prefix))return prefix;
  for(let i=2;i<=999;i+=1) {
    const suffix='-'+i;
    const proposal=prefix.slice(0,120-suffix.length)+suffix;
    if(!existing.has(proposal))return proposal;
  }
  return '';
}

export function getDepartmentSuggestions(modelId, query = '', approvedRecords = []) {
  const model = ORGANIZATION_BUSINESS_MODELS.find(item => item.id === modelId)
    || ORGANIZATION_BUSINESS_MODELS[0];
  const normalizedQuery = query.trim().toLocaleLowerCase();
  const existingNames = new Set(
    approvedRecords.filter(row => row?.kind === 'DEPARTMENT')
      .map(row => String(row.name || '').trim().toLocaleLowerCase())
  );
  return model.departments
    .filter(name => !existingNames.has(name.toLocaleLowerCase()))
    .filter(name => !normalizedQuery || name.toLocaleLowerCase().includes(normalizedQuery));
}

/**
 * ARTIFACT: client/src/components/hr/organizationDepartmentCatalog.js
 * VERSION: v2.3.0-HR05-COLLISION-SAFE-DEPARTMENT-DRAFTS
 * AUTHORITY BOUNDARY: Presentation/projection only; Python EOS owns authorizations and decisions.
 * TENANT POSTURE: Exact authorized tenant only; no cross-tenant records, Owner or root fallback.
 * FAIL-CLOSED POSTURE: Missing or contradictory evidence is denied/unavailable, never approved.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
