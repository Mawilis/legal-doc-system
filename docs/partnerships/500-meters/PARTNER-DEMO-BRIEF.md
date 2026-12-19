# WILSY OS × 500 Meters — Synthetic POS Demonstration Brief

**Version:** v1.0.0-500METERS-PARTNER-DEMO-BRIEF-20261219  
**Audience:** 500 Meters leadership, retail operations and technology stakeholders  
**Classification:** DISCUSSION PROPOSAL — NOT A PARTNERSHIP ANNOUNCEMENT  
**Data posture:** Synthetic demonstration only  
**Production / partner effect:** None.

## Purpose

Invite 500 Meters to a technical and operational discovery session using a synthetic shop demonstration of WILSY OS's existing authenticated online POS capability. The objective is to validate whether WILSY can complement 500 Meters' shop network and existing owner/supplier processes—not to replace or duplicate them.

## What the synthetic demonstration can show

1. An authenticated cashier enters the protected WILSY POS workspace.
2. EOS returns only the shop locations assigned to that cashier.
3. The cashier records a synthetic sale with line items, quantities and amounts.
4. The sale is durably recorded and can be retrieved for readback.
5. The system rejects a divergent replay and denies an unassigned location.
6. The cashier records cash-tender evidence separately from the sale.
7. The cashier can create bounded return/refund intents without asserting that money has been refunded.
8. An electronic tender intent remains separate from payment execution and settlement.

## What this demonstration does not claim

- No live 500 Meters shop, owner, supplier, customer or product data is used.
- No live 500 Meters API or private integration documentation has been accessed.
- No purchase-order, goods-receipt, retail product master, barcode or stock movement system is claimed.
- No offline/mobile till capability is claimed.
- No card/bank/wallet payment or refund is executed; Kennel EOS remains the exclusive financial execution authority and the inspected runtime has no bound POS provider.
- No partnership, endorsement, supplier status, exclusivity, investment or commercial agreement is claimed.

## Proposed discovery agenda

| Topic | Questions to resolve jointly |
|---|---|
| Current shop POS | What system is used at pilot shops today? Who owns devices, support and transaction data? |
| Shop identity | Which system is authoritative for cooperative member, owner, shop and location identifiers? |
| Product catalogue | Who owns GTIN/barcodes, network SKU, local SKU, pack sizes, units, pricing and tax classification? |
| Inventory | Who owns stock-on-hand, receiving, transfers, returns, counts, expiry, shrinkage and stock valuation? |
| Procurement | Are suppliers and purchase orders managed centrally, by a cooperative, by each shop, or by a distributor? |
| Payments | Which providers and settlement accounts are approved? What execution, reconciliation and refund evidence is required? |
| Connectivity | What are the real power, network, device and offline constraints at pilot shops? |
| Data governance | What data may be shared, for what purpose, under which POPIA roles, consent, retention and incident controls? |
| Pilot operations | Which shop, sponsor, training/support model, budget, success measures and rollback process are approved? |

## Proposed next step

A 60–90 minute discovery meeting with 500 Meters' retail operations and technology leads. If there is mutual interest, agree a written technical scope and a synthetic sandbox mapping exercise before discussing any live-shop pilot.

A controlled shop pilot should only be proposed after:
- the shop and operating sponsor are jointly selected;
- WILSY and 500 Meters agree systems of record and integration identifiers;
- product, stock, procurement and payment boundaries are documented;
- data protection, security, support, training and incident ownership are approved;
- a nonproduction/live-pilot budget and deployment path are explicitly authorized.

## WILSY evidence pack available for review

- Internal forensic POS/procurement/payment/offline map: `FORENSIC-ROUTE-AUTHORITY-MAP.md`.
- Synthetic cashier demonstration instructions: `SYNTHETIC-POS-DEMO-RUNBOOK.md`.
- POS route, UI and real-Mongo certification: see draft PR #502 and its latest CI checks.

**Positioning:** WILSY proposes a discovery conversation and a synthetic demonstration of existing capabilities. Any partnership or live pilot is subject to 500 Meters' interest, verification, written agreement and separate approval.
