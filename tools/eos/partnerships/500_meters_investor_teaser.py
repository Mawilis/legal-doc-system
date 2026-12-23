#!/usr/bin/env python3
"""
===============================================================================
WILSY OS — 500 METERS INVESTOR TEASER GENERATOR
TITLE: WILSY OS Strategic Retail Operations Teaser
VERSION: v1.1.0-500METERS-POS-CERTIFIED-TEASER-20261219
AUTHORITY: Investor/partner discussion material only; no commercial or deployment authority.
EPITOME: Generates a concise investor-facing WILSY OS / 500 Meters discovery teaser.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/partnerships/500_meters_investor_teaser.py
COLLABORATION / OWNERSHIP: Wilson Khanyezi, Wilsy (Pty) Ltd; Core Systems Engineering Agent.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG:
- v1.1.0-500METERS-POS-CERTIFIED-TEASER-20261219: Aligns investor claims to authenticated synthetic cashier browser evidence for sale/readback, cash evidence, cash-up, immutable closeout, exact/divergent replay, return/refund intent and final evidence readback; explicitly distinguishes intent from inventory return or financial execution.
COMPLIANCE: Synthetic-only evidence; no partner endorsement or securities offer.
SECURITY / PRIVACY POSTURE: No credentials, customer records or partner personal data.
TENANT POSTURE: No live tenant or 500 Meters system accessed.
AUTHORITY BOUNDARY: Discussion artifact only; no agreement, integration or deployment.
FINANCIAL AUTHORITY BOUNDARY: No payment or investment execution authority.
===============================================================================
"""
import argparse
from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, HRFlowable

PRIMARY, NAVY, GOLD = HexColor("#0F172A"), HexColor("#1E3A8A"), HexColor("#D97706")
TEXT, MUTED, PALE, BORDER = HexColor("#334155"), HexColor("#64748B"), HexColor("#F8FAFC"), HexColor("#CBD5E1")
WHITE = colors.white

def build(output_path):
    s = getSampleStyleSheet()
    defs = [
        ("Eyebrow","Normal",8,11,GOLD,8),("CoverTitle","Title",30,34,PRIMARY,10),
        ("CoverSub","Normal",13,19,NAVY,14),("H1x","Heading1",19,23,PRIMARY,8),
        ("H2x","Heading2",11,14,NAVY,5),("Bodyx","BodyText",9,13.2,TEXT,6),
        ("Smallx","BodyText",7.5,10.2,MUTED,4),("CardBody","Normal",8.2,11.5,TEXT,0),
        ("TableHead","Normal",7.5,9,WHITE,0),("TableCell","Normal",7.4,9.6,TEXT,0),
        ("TableCellBold","Normal",7.5,9.6,PRIMARY,0)]
    for name,parent,size,leading,color,after in defs:
        s.add(ParagraphStyle(name=name,parent=s[parent],fontName="Helvetica-Bold" if name in ("Eyebrow","TableHead","TableCellBold","CoverTitle","H1x","H2x") else "Helvetica",fontSize=size,leading=leading,textColor=color,spaceAfter=after))
    def p(t,st="Bodyx"): return Paragraph(t,s[st])
    def bullet(t): return p('<font color="#D97706"><b>•</b></font>&nbsp;&nbsp;'+t)
    def footer(c,d):
        c.saveState(); w,h=A4; c.setStrokeColor(BORDER); c.setLineWidth(.5); c.line(18*mm,14*mm,w-18*mm,14*mm)
        c.setFont("Helvetica-Bold",7); c.setFillColor(NAVY); c.drawString(18*mm,9*mm,"WILSY OS  |  SOVEREIGN OPERATIONS INFRASTRUCTURE")
        c.setFont("Helvetica",7); c.setFillColor(MUTED); c.drawRightString(w-18*mm,9*mm,f"CONFIDENTIAL DISCUSSION DRAFT  •  {d.page}"); c.restoreState()
    doc=SimpleDocTemplate(output_path,pagesize=A4,rightMargin=18*mm,leftMargin=18*mm,topMargin=17*mm,bottomMargin=21*mm,title="WILSY OS — Investor Teaser for Themba",author="Wilsy (Pty) Ltd")
    story=[
        Spacer(1,7*mm),p("WILSY (PTY) LTD  /  INVESTOR & STRATEGIC PARTNER TEASER","Eyebrow"),
        p("WILSY OS","CoverTitle"),p("A sovereign operating platform for trusted retail and enterprise operations.","CoverSub"),
        HRFlowable(width="100%",thickness=2,color=GOLD,spaceAfter=13),p("A partnership opportunity around the operating layer behind the shop","H1x"),
        p("South Africa’s independent retail and township-shop ecosystem needs more than a till screen. It needs dependable transaction records, shop-level authority, clear operational controls and a path to connect sales with stock, suppliers and network oversight. WILSY OS is being developed as a modular operating platform to support that journey—starting with a carefully bounded POS foundation."),
        Table([[p("<b>THE PLATFORM THESIS</b><br/>One governed operating layer connecting people, shops, transactions and evidence.","CardBody"),p("<b>THE FIRST VERTICAL</b><br/>An authenticated POS workspace with tenant/location controls and durable sale records.","CardBody"),p("<b>THE COMMERCIAL PATH</b><br/>Prove one controlled shop workflow, then expand only against agreed partner requirements.","CardBody")]],colWidths=[55*mm]*3,style=TableStyle([("BACKGROUND",(0,0),(-1,-1),PALE),("BOX",(0,0),(-1,-1),.7,BORDER),("INNERGRID",(0,0),(-1,-1),.5,BORDER),("VALIGN",(0,0),(-1,-1),"TOP"),("LEFTPADDING",(0,0),(-1,-1),9),("RIGHTPADDING",(0,0),(-1,-1),9),("TOPPADDING",(0,0),(-1,-1),10),("BOTTOMPADDING",(0,0),(-1,-1),10)])),
        Spacer(1,8*mm),p("Why this conversation matters","H2x"),
        p("500 Meters’ public proposition describes a cooperative retail-enablement network focused on standardised shops, point-of-sale capability, stock visibility, collective buying, distribution and supplier relationships. That creates a relevant discovery opportunity for a technology partner whose role could be to complement the network—not replace its member, shop or supplier relationships."),
        p("<b>Strategic hypothesis:</b> WILSY OS could provide a governed shop-operations layer that helps connect authenticated till activity with reliable records and, over time, agreed inventory, procurement and network reporting workflows."),
        p("Prepared for: Themba  •  Purpose: support an investor / strategic-partner meeting discussion  •  19 December 2026","Smallx"),
        PageBreak(),p("What WILSY OS can demonstrate today","H1x"),
        p("The current POS work is a real engineering foundation, not a claim that a complete retail network platform is already deployed. The authenticated synthetic cashier browser journey and disposable Mongo replica-set certification exercise the following bounded capabilities:")
    ]
    cap=[
        [p("CAPABILITY","TableHead"),p("WHAT IT MEANS","TableHead"),p("EVIDENCE STATUS","TableHead")],
        [p("<b>Protected cashier workspace</b>","TableCellBold"),p("A cashier enters the protected <b>/pos</b> workspace and EOS returns only locations assigned to that principal.","TableCell"),p("Authenticated synthetic browser journey passed.","TableCell")],
        [p("<b>Tenant and location authority</b>","TableCellBold"),p("Cashier actions are bound to EOS tenant permissions, active POS entitlement and an active assigned shop location.","TableCell"),p("Authorization contracts and service path present; no browser-supplied tenant identity is trusted.","TableCell")],
        [p("<b>Sale creation and readback</b>","TableCellBold"),p("Catalogue-backed product reference and quantity create a durable sale with server-owned retail snapshot; sale and evidence can be read back.","TableCell"),p("Authenticated browser and real-replica-set certification passed.","TableCell")],
        [p("<b>Replay protection</b>","TableCellBold"),p("An identical command is idempotent; a divergent replay under the same identity is rejected.","TableCell"),p("Automated persistence tests cover replay and conflict behaviour.","TableCell")],
        [p("<b>Cash evidence</b>","TableCellBold"),p("Cash received and change are recorded; retained cash contributes to expected drawer; cashier records counted closeout and retrieves immutable closeout evidence.","TableCell"),p("Authenticated browser journey passed; closeout readback and drawer variance asserted.","TableCell")],
        [p("<b>Payment boundary</b>","TableCellBold"),p("Exact closeout replay returns the original result; divergent replay is rejected. Return and refund intents are recorded without claiming stock returned or money paid.","TableCell"),p("Synthetic browser journey asserts exact/divergent replay and final return/refund evidence readback. Kennel EOS retains execution authority.","TableCell")]]
    story += [Table(cap,colWidths=[39*mm,78*mm,48*mm],repeatRows=1,style=TableStyle([("BACKGROUND",(0,0),(-1,0),NAVY),("GRID",(0,0),(-1,-1),.45,BORDER),("ROWBACKGROUNDS",(0,1),(-1,-1),[WHITE,PALE]),("VALIGN",(0,0),(-1,-1),"TOP"),("LEFTPADDING",(0,0),(-1,-1),6),("RIGHTPADDING",(0,0),(-1,-1),6),("TOPPADDING",(0,0),(-1,-1),6),("BOTTOMPADDING",(0,0),(-1,-1),6)])),Spacer(1,6*mm),p("What this foundation is designed to unlock","H2x")]
    story += [bullet("<b>Shop operations:</b> a consistent, authenticated transaction workflow tied to the right shop and operator."),bullet("<b>Operational integrity:</b> durable sale records, idempotency, scoped readback and evidence that can be audited."),bullet("<b>Integration readiness:</b> explicit boundaries for connecting to partner-owned member, shop, supplier and payment systems."),bullet("<b>Measured expansion:</b> a path from synthetic proof to a sandbox and then a jointly approved, limited pilot.")]
    story += [Spacer(1,2*mm),Table([[p("<b>Important:</b> The current demonstration is synthetic and online. It does not establish live 500 Meters integration, a production shop deployment, offline till, or electronic payment processing. Return/refund intent is not a stock movement or payout. Retail inventory, procurement and provider integrations require their own partner-aligned scope and certification.","CardBody")]],colWidths=[165*mm],style=TableStyle([("BACKGROUND",(0,0),(-1,-1),HexColor("#FFF7ED")),("BOX",(0,0),(-1,-1),.7,GOLD),("LEFTPADDING",(0,0),(-1,-1),10),("RIGHTPADDING",(0,0),(-1,-1),10),("TOPPADDING",(0,0),(-1,-1),9),("BOTTOMPADDING",(0,0),(-1,-1),9)])),PageBreak(),
        p("The opportunity with 500 Meters","H1x"),
        p("The fit is strongest where 500 Meters’ network model meets shop-level execution: standardised till operations, dependable transaction records and a future route to stock and supplier visibility. WILSY OS should be positioned as a complementary technology partner. 500 Meters should retain authority over its cooperative membership, shop admission, network relationships and any systems it already operates."),
        p("A practical partnership sequence","H2x")]
    stages=[
        [p("STAGE","TableHead"),p("WORK","TableHead"),p("EXIT EVIDENCE","TableHead")],
        [p("<b>1 · Discovery</b>","TableCellBold"),p("Meet operations, technology and leadership; map the current POS, shop, product and supplier landscape.","TableCell"),p("Named sponsors, agreed problem statement, current-system map and data/authority boundaries.","TableCell")],
        [p("<b>2 · Sandbox proof</b>","TableCellBold"),p("Use synthetic shop, cashier, product and sales records; demonstrate the authenticated POS flow.","TableCell"),p("Agreed test cases, readback, replay, isolation and audit evidence.","TableCell")],
        [p("<b>3 · Controlled pilot</b>","TableCellBold"),p("Select one shop or a small cohort only after scope, budget, support and data roles are approved.","TableCell"),p("Written pilot scope, training, rollback, service measures and approved nonproduction/production plan.","TableCell")],
        [p("<b>4 · Scale decision</b>","TableCellBold"),p("Evaluate measured outcomes and add inventory, procurement or payment integrations only when ready.","TableCell"),p("Unit economics, reliability, reconciliation, support performance and a separately approved scale case.","TableCell")]]
    story += [Table(stages,colWidths=[31*mm,73*mm,61*mm],repeatRows=1,style=TableStyle([("BACKGROUND",(0,0),(-1,0),NAVY),("GRID",(0,0),(-1,-1),.45,BORDER),("ROWBACKGROUNDS",(0,1),(-1,-1),[WHITE,PALE]),("VALIGN",(0,0),(-1,-1),"TOP"),("LEFTPADDING",(0,0),(-1,-1),6),("RIGHTPADDING",(0,0),(-1,-1),6),("TOPPADDING",(0,0),(-1,-1),6),("BOTTOMPADDING",(0,0),(-1,-1),6)])),Spacer(1,5*mm),p("The investor discussion","H2x"),
        p("The investment case is to build repeatable, governed operating infrastructure around real shop workflows—starting with a narrow POS proof and expanding only where partner demand and evidence justify it. Potential commercial structures to explore include per-shop software subscriptions, implementation and support services, and separately scoped integration work. These are discussion hypotheses, not agreed pricing."),
        p("Questions to resolve in the meeting","H2x"),
        bullet("Is the immediate need a POS product, a technology implementation partner, or a longer-term strategic platform partner?"),
        bullet("What is already deployed in pilot shops, and who owns the POS, product catalogue, pricing, stock and supplier records?"),
        bullet("Which one-shop workflow would create the clearest measurable proof in the shortest time?"),
        bullet("Who would sponsor the technical discovery, approve a pilot and own the commercial decision?"),
        bullet("What pilot budget, procurement route, data-sharing rules and success measures would apply?"),
        p("A focused next step","H2x"),
        p("<b>Request a 45–60 minute discovery meeting</b> with the 500 Meters leadership, operations and technology representatives. The objective is to agree the current-state map, identify one pilot-shaped problem and decide whether a jointly governed sandbox proof is worthwhile."),
        p("<b>Positioning:</b> WILSY OS is presenting a technology opportunity for discussion. This document is not an offer to sell securities, a valuation, a funding commitment, a partnership agreement, an endorsement or evidence that 500 Meters has selected WILSY OS. All partner scope, commercial terms and deployment decisions remain subject to due diligence and written approval.","Smallx"),
        p("<b>WILSY (PTY) LTD</b>  |  WILSY OS  |  South Africa","Smallx"),
        p("Prepared 19 December 2026  •  Discussion copy for Themba  •  Version 1.1","Smallx")]
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    return output_path

if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",default="WILSY_OS_Investor_Teaser_Themba_2026-12-19.pdf")
    args=parser.parse_args()
    print(build(args.output))

# ARTIFACT: WILSY OS 500 Meters Investor Teaser Generator
# VERSION: v1.1.0-500METERS-POS-CERTIFIED-TEASER-20261219
# AUTHORITY BOUNDARY: Investor/partner discussion material only; no agreement or deployment authority.
# TENANT POSTURE: Synthetic-only; no live partner or customer tenant accessed.
# FAIL-CLOSED POSTURE: Unverified capabilities are explicitly identified as discovery or pilot gates.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; this generator has no financial authority.
# END OF WILSY OS SOVEREIGN ARTIFACT
