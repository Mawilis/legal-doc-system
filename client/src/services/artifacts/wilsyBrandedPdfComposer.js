/**
 * TITLE: WILSY OS Sovereign Branded PDF Composition
 * VERSION: v1.3.2-SEMANTIC-DOCUMENT-STATUS
 * AUTHORITY: WILSY OS Core Governance — presentation only
 * EPITOME: Reusable tenant-scoped letterhead, metadata, paginated sections and custody-neutral footer for EOS-owned records.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/services/artifacts/wilsyBrandedPdfComposer.js
 * COLLABORATION / OWNERSHIP: Official WILSY logo asset, jsPDF, HR, Legal, Finance, Projects and authorized document exports.
 * CERTIFICATION / UPDATE DATE: 2026-12-09
 * CHANGELOG: v1.3.2-SEMANTIC-DOCUMENT-STATUS supports explicit caller-selected semantic status foreground and sentence-case text, preserving legacy callers by default.
 * HISTORICAL CHANGELOG: v1.3.1-SOVEREIGN-HEADER-REPAIR restores literal header line boundaries; runtime PDF composition unchanged.
 * HISTORICAL CHANGELOG: v1.3.0-ENTERPRISE-DOCUMENT-STATUS calculates metadata row position after pagination and rejects oversized rows, keeping brand layout and EOS custody semantics unchanged.
 * HISTORICAL CHANGELOG: v1.3.0-ENTERPRISE-DOCUMENT-STATUS tightens repeated metadata and section spacing while retaining page guards, official brand artwork and readable body typography.

 * HISTORICAL CHANGELOG: v1.3.0-ENTERPRISE-DOCUMENT-STATUS keeps short paragraphs intact across page boundaries, and ensures at least two continued lines for longer blocks.

 * HISTORICAL CHANGELOG: v1.3.0-ENTERPRISE-DOCUMENT-STATUS keeps section titles and at least two body lines together when moving to a new page.

 * HISTORICAL CHANGELOG: v1.3.0-ENTERPRISE-DOCUMENT-STATUS renders a compact source-labelled document status aligned with the title without changing page flow or claiming approval.

 * HISTORICAL CHANGELOG: v1.0.0-ENTERPRISE-DOCUMENT-FOUNDATION established first-party branded document composition.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19; GDPR Article 32.
 * SECURITY / PRIVACY POSTURE: No external logos, requests or document persistence; confidential record stays in-memory until canonical EOS custody.
 * TENANT BOUNDARY: Caller supplies verified tenant-owned branding and exact record context; no inferred tenant values.
 * AUTHORITY BOUNDARY: Document presentation does not authorize screening, admission, hiring, payments or custody.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns financial execution.
 */
import { jsPDF } from 'jspdf';
import wilsyLogoUrl from '../../assets/logo/wilsy-logo.svg';

const NAVY = [15, 35, 64];
const INK = [24, 52, 81];
const MUTED = [70, 91, 111];
const RULE = [210, 222, 235];
const PAGE_MARGIN = 43;
const FOOTER_TOP = 791;

/**
 * Load the existing Founder-approved logo as an in-memory bitmap. Fail closed:
 * a branded export must never quietly replace the official mark with a fake.
 */
const officialLogoImage = async () => {
  const img = new Image();
  img.decoding = 'async';
  img.src = wilsyLogoUrl;
  await new Promise((resolve, reject) => {
    img.onload = resolve;
    img.onerror = () => reject(new Error('WILSY_OFFICIAL_BRAND_ASSET_UNAVAILABLE'));
    if (img.complete && img.naturalWidth > 0) resolve();
  });
  if (!img.naturalWidth || !img.naturalHeight) {
    throw new Error('WILSY_OFFICIAL_BRAND_ASSET_INVALID');
  }
  const canvas = document.createElement('canvas');
  canvas.width = 900;
  canvas.height = 260;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('WILSY_OFFICIAL_BRAND_RENDER_UNAVAILABLE');
  ctx.drawImage(img, 0, 0, 900, 260);
  return canvas.toDataURL('image/png');
};

/**
 * Creates an entirely in-memory institutional PDF. No external authority, PII
 * logging, persistent storage or tenant fallback is introduced.
 *
 * @param {{companyName:string,tenantId:string,area:string,title:string,
 * documentRef:string,recordedAt:string,metadata:Array<{label:string,value:string}>,
 * sections:Array<{title:string,text:string}>,documentStatus?:string,documentStatusTone?:'attention'|'success'|'danger'|'progress'|'neutral',classification?:string,
 * custodyText?:string}} source - Caller-authorized business context.
 * @returns {Promise<jsPDF>} Paginated document ready for original EOS evidence upload.
 */
export const composeWilsyBrandedPdf = async (source) => {
  const required = ['companyName', 'tenantId', 'area', 'title', 'documentRef', 'recordedAt'];
  for (const key of required) {
    if (typeof source?.[key] !== 'string' || !source[key].trim()) {
      throw new Error('WILSY_DOCUMENT_CONTEXT_REQUIRED_' + key.toUpperCase());
    }
  }
  if (!Array.isArray(source.metadata) || !Array.isArray(source.sections)
    || source.sections.length === 0) {
    throw new Error('WILSY_DOCUMENT_CONTENT_REQUIRED');
  }
  const logo = await officialLogoImage();
  const pdf = new jsPDF({unit:'pt', format:'a4', compress:true});
  const width = pdf.internal.pageSize.getWidth();
  const height = pdf.internal.pageSize.getHeight();
  const contentWidth = width - PAGE_MARGIN * 2;
  let y = 150;
  let page = 1;

  const header = () => {
    pdf.setFillColor(...NAVY);
    pdf.rect(0, 0, width, 108, 'F');
    // Official composite artwork (square mark + WILSY wordmark), no substitute.
    pdf.addImage(logo, 'PNG', PAGE_MARGIN, 17, 170, 49);
    pdf.setDrawColor(191, 158, 95);
    pdf.setLineWidth(1.5);
    pdf.line(PAGE_MARGIN, 112, width - PAGE_MARGIN, 112);
    pdf.setTextColor(255, 255, 255);
    pdf.setFont('helvetica', 'bold');
    pdf.setFontSize(10);
    pdf.text(source.companyName, width - PAGE_MARGIN, 36, {align:'right'});
    pdf.setFont('helvetica', 'normal');
    pdf.setFontSize(8);
    pdf.text(source.area, width - PAGE_MARGIN, 51, {align:'right'});
    pdf.text('INTERNAL RECORD', width - PAGE_MARGIN, 65, {align:'right'});
    y = 150;
  };
  const footer = () => {
    pdf.setDrawColor(...RULE);
    pdf.setLineWidth(.75);
    pdf.line(PAGE_MARGIN, FOOTER_TOP, width - PAGE_MARGIN, FOOTER_TOP);
    pdf.setTextColor(...MUTED);
    pdf.setFont('helvetica','normal');
    pdf.setFontSize(8);
    pdf.text(source.classification || 'CONFIDENTIAL - AUTHORIZED ACCESS ONLY', PAGE_MARGIN, FOOTER_TOP + 14);
    pdf.text('WILSY OS | ' + source.area, PAGE_MARGIN, FOOTER_TOP + 27);
    pdf.text('Page ' + page, width - PAGE_MARGIN, FOOTER_TOP + 27, {align:'right'});
  };
  const newPage = () => {
    footer();
    pdf.addPage();
    page += 1;
    header();
  };
  const guard = (needed) => {
    if (y + needed > FOOTER_TOP - 17) newPage();
  };
  const textBlock = (value, options = {}) => {
    const size = options.size || 10;
    const leading = options.leading || 15;
    const left = options.left ?? PAGE_MARGIN;
    const available = options.width || contentWidth;
    pdf.setFont('helvetica', options.bold ? 'bold' : 'normal');
    pdf.setFontSize(size);
    pdf.setTextColor(...(options.color || INK));
    const lines = pdf.splitTextToSize(String(value ?? ''), available);
    const remaining = FOOTER_TOP - 17 - y;
    const completeHeight = lines.length * leading;
    // Never orphan a final sentence or leave a one-line continuation.
    // If the paragraph can fit on a fresh page, move the entire paragraph.
    if (completeHeight <= FOOTER_TOP - 17 - 150 && completeHeight > remaining) newPage();
    for (let i=0; i<lines.length; i++) {
      const leftOnPage = Math.floor((FOOTER_TOP - 17 - y) / leading);
      if (leftOnPage < Math.min(2, lines.length - i)) newPage();
      pdf.text(String(lines[i]), left, y);
      y += leading;
    }
    return lines.length;
  };
  header();
  textBlock(source.title, {size:19, leading:25, bold:true, color:NAVY});
  if (typeof source.documentStatus === 'string' && source.documentStatus.trim()) {
    // Source-labelled review state, never a synthetic approval badge.
    const semanticColors={attention:[146,64,14],success:[22,101,52],danger:[153,27,27],progress:[30,64,175],neutral:INK};
    const semanticColor=Object.prototype.hasOwnProperty.call(semanticColors,source.documentStatusTone) ? semanticColors[source.documentStatusTone] : null;
    if(semanticColor){
      textBlock(source.documentStatus.trim().slice(0,80), {size:9,leading:14,bold:true,color:semanticColor});
    } else {
    const label=source.documentStatus.trim().slice(0,48).toUpperCase();
    const boxWidth=156;
    pdf.setDrawColor(146, 166, 187);
    pdf.setFillColor(240, 246, 253);
    pdf.roundedRect(width-PAGE_MARGIN-boxWidth, y-19, boxWidth, 20, 4, 4, 'FD');
    pdf.setFont('helvetica','bold');
    pdf.setFontSize(8.5);
    pdf.setTextColor(...NAVY);
    pdf.text(label, width-PAGE_MARGIN-boxWidth/2, y-5, {align:'center'});
    }
  }
  textBlock('Record reference  ' + source.documentRef, {size:8.5,leading:15,color:MUTED});
  textBlock('Recorded  ' + source.recordedAt, {size:8.5,leading:15,color:MUTED});
  y += 13;

  // Structured metadata rows flow naturally to multiple pages when values wrap.
  for (const entry of source.metadata) {
    if (!entry || !entry.label) continue;
    const labelLines = pdf.splitTextToSize(String(entry.label), 125);
    const valueLines = pdf.splitTextToSize(String(entry.value ?? 'Not recorded'), contentWidth - 155);
    const count = Math.max(labelLines.length, valueLines.length);
    const rowHeight = Math.max(27, count * 12 + 12);
    if (rowHeight > FOOTER_TOP - 190) throw new Error('WILSY_DOCUMENT_METADATA_TOO_LONG');
    guard(rowHeight);
    const rowStart = y;
    pdf.setFillColor(246, 249, 253);
    pdf.roundedRect(PAGE_MARGIN, y, contentWidth, rowHeight, 4, 4, 'F');
    pdf.setTextColor(...MUTED);
    pdf.setFont('helvetica','bold');
    pdf.setFontSize(9);
    pdf.text(labelLines, PAGE_MARGIN + 12, rowStart + 17);
    pdf.setTextColor(...INK);
    pdf.setFont('helvetica','normal');
    pdf.text(valueLines, PAGE_MARGIN + 146, rowStart + 17);
    y += rowHeight + 3;
  }
  y += 10;
  for (const section of source.sections) {
    if (!section?.title || typeof section.text !== 'string') {
      throw new Error('WILSY_DOCUMENT_SECTION_INVALID');
    }
    // Keep the section heading together with at least the first two lines of
    // body text; a heading alone at the page foot is not an acceptable report.
    pdf.setFont('helvetica','normal');
    pdf.setFontSize(10);
    const bodyLines = pdf.splitTextToSize(section.text, contentWidth);
    guard(20 + 3 + Math.min(bodyLines.length,2) * 14.5);
    pdf.setFillColor(...NAVY);
    pdf.rect(PAGE_MARGIN, y - 10, 3, 19, 'F');
    textBlock(section.title, {size:11.5, leading:20, bold:true, color:NAVY, left:PAGE_MARGIN+12,width:contentWidth-12});
    y += 3;
    textBlock(section.text, {size:10,leading:14.5});
    y += 11;
  }
  guard(42);
  pdf.setTextColor(...MUTED);
  textBlock(source.custodyText || 'Prepared for independent EOS custody verification. Generation is not proof of approval, signature or employment.', {size:8.5,leading:14,color:MUTED});
  footer();
  return pdf;
};

export default composeWilsyBrandedPdf;

/* ARTIFACT: client/src/services/artifacts/wilsyBrandedPdfComposer.js
 * VERSION: v1.3.2-SEMANTIC-DOCUMENT-STATUS
 * AUTHORITY BOUNDARY: Formatting only; no EOS business authority.
 * TENANT POSTURE: Exact caller-provided tenant and record context required.
 * FAIL-CLOSED POSTURE: Unavailable official artwork or invalid record context aborts document creation.
 * FINANCIAL EXECUTION AUTHORITY: None.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
