# PAYTWIN: Market Research and Business Model

Last updated: 2 December 2026

> Status: This document contains secondary research and clearly labelled commercial assumptions. It does not claim that customer interviews or willingness-to-pay validation have already happened.

## Executive finding

PAYTWIN addresses a current, explicitly recognized Bangladesh export-sector problem. On 16 November 2026, Bangladesh Bank advised authorized dealers to raise exporter awareness about cyber fraud in business communications. The circular specifically says that changes to buyers' or sellers' bank details or payment instructions should be independently verified through previously established contact channels before being acted upon.

PAYTWIN does not replace that independent contact. It gives the exporter, separate approver and overseas buyer a shared version record showing which instruction is currently approved, what changed and whether a transaction refers to an obsolete version.

## Evidence base

### 1. The problem is Bangladesh-specific and current

Bangladesh Bank's **FEPD-1 Circular Letter No. 22**, dated 16 November 2026, identifies cyber-fraud risks in export transactions, including manipulated export documents and fraudulent payment-instruction changes. It recommends secure communications, independent verification of changed payment details through established channels and prompt reporting of suspicious changes.

Source: [Bangladesh Bank — Preventive measures against cyber fraud in export transactions](https://www.bb.org.bd/mediaroom/circulars/fepd/nov162026fepd-1l22e.pdf)

### 2. The addressable export economy is substantial

Bangladesh Bank reports USD 43.56 billion in goods-export receipts and USD 6.92 billion in service-export receipts for FY2024–25. Together, goods and services generated approximately USD 50.47 billion in export receipts.

Source: [Bangladesh Bank — Review on Export Receipts of Goods and Services 2024–25](https://www.bb.org.bd/pub/annual/expreceipt/export_rcept_2024_2025.pdf)

This figure describes the economic activity exposed to cross-border payment processes. It is not PAYTWIN's software revenue opportunity.

### 3. A focused initial market exists

The BGMEA ESG Data Disclosure Platform describes roughly 2,500 currently active registered BGMEA members. The Export Promotion Bureau also maintains an exporter database spanning garment, knitwear, jute, leather, agriculture, plastics, ceramics and other sectors.

Sources:

- [BGMEA ESG Data Disclosure Platform — About](https://esg.bgmea.com.bd/about)
- [Export Promotion Bureau — Exporter Database](https://edb.epb.gov.bd/)

The initial beachhead should be export-oriented SMEs and mid-sized factories that:

- receive payments from multiple overseas buyers;
- communicate payment instructions through email or documents;
- have separate commercial and finance roles;
- do not already have a buyer-facing payment-instruction verification portal; and
- need an auditable but operationally simple process.

### 4. The threat is internationally recognized

The FBI's Internet Crime Complaint Center reported USD 2.77 billion in Business Email Compromise losses in 2024. Its prevention guidance recommends secondary channels or two-factor processes for account-information changes.

Sources:

- [FBI IC3 — 2024 Internet Crime Report](https://www.ic3.gov/AnnualReport/Reports/2024_IC3Report.pdf)
- [FBI IC3 — Business Email Compromise: The $55 Billion Scam](https://www.ic3.gov/PSA/2024/PSA240911)

These are international figures, not estimates of losses in Bangladesh.

## Target users and customers

| Role | Need | PAYTWIN value |
|---|---|---|
| Export commercial officer | Propose a legitimate instruction change without creating ambiguity | Creates a traceable proposed version |
| Finance/compliance approver | Review exactly what changed and prevent self-approval | Side-by-side comparison and separate decision |
| Overseas buyer/accounts-payable team | Know whether the version on a transaction is current | Buyer-facing version check and revalidation result |
| Export-company owner/CFO | Reduce operational uncertainty and prove process discipline | Audit history and approval policy |
| Authorized dealer bank, later-stage partner | Improve exporter awareness and process consistency | Possible referral or enterprise distribution channel; no bank decision-making claim |

### Primary economic customer

The recommended first paying customer is the **Bangladeshi exporter**, not the overseas buyer. The exporter controls its internal approval workflow and benefits from giving every buyer a consistent verification method.

## Alternatives and differentiation

| Existing alternative | Strength | Gap PAYTWIN addresses |
|---|---|---|
| Email chains | Already universal | Conflicting copies, weak version visibility and difficult audit history |
| Phone or WhatsApp confirmation | Direct human verification | Hard to scale, inconsistent recordkeeping and no shared version reference |
| ERP approval modules | Integrated with large enterprises | Often expensive, internal-only and not designed for lightweight buyer verification |
| Bank confirmation | High-trust channel | Not a shared exporter-controlled workflow and may happen late in the payment process |

PAYTWIN's differentiation is deliberately narrow: **version control plus separation of duties plus buyer verification**. It does not claim to verify bank-account ownership, guarantee authenticity, replace banks or block payments.

## Business model hypothesis

### Product model

Business-to-business software subscription paid by the exporter.

| Plan | Proposed price | Intended customer | Included hypothesis |
|---|---:|---|---|
| Pilot | Free for 30 days | First validation customers | Limited users and instructions; structured feedback required |
| SME | BDT 3,000/month | Small and mid-sized exporters | Up to 10 users, version workflow, buyer checks and audit history |
| Growth | BDT 8,000/month | Larger exporters | More users, multiple entities, analytics and integrations |
| Enterprise | Custom | Groups, associations or financial partners | SSO, policy controls, support and integration work |

These prices are hypotheses and must not be presented as validated willingness to pay until customer interviews or pilot commitments support them.

### Distribution hypothesis

1. Founder-led pilots with export SMEs.
2. Referrals through exporter associations and chambers.
3. Partnerships with ERP/accounting vendors and freight-forwarding networks.
4. Later-stage awareness or referral collaboration with authorized dealer banks, subject to legal and compliance review.

### Illustrative unit economics

The following model is a planning scenario, not a forecast.

| Item | Assumption |
|---|---:|
| SME subscription | BDT 3,000/month |
| Estimated variable software/support cost | BDT 500/customer/month |
| Contribution before salaries and acquisition | BDT 2,500/customer/month |
| Illustrative contribution margin | 83% |
| First-year target | 100 paying exporters |
| Illustrative annual recurring revenue at 100 customers | BDT 3,600,000 |
| Illustrative annual variable cost at 100 customers | BDT 600,000 |

The cost assumption must be replaced after real hosting, SMS, support and integration costs are measured.

## Market-sizing hypothesis

Use a bottom-up model rather than claiming a percentage of Bangladesh's export value.

### Initial serviceable market

- Initial proxy population: approximately 2,500 active BGMEA member factories.
- Assumed SME-plan price: BDT 3,000 per month.
- Illustrative annual subscription opportunity: 2,500 × BDT 3,000 × 12 = **BDT 90 million annually**.

This is a narrow planning estimate for one association-based segment. It is not a validated total addressable market and excludes non-garment exporters, larger plans and international expansion.

### Obtainable first-year target

- 100 paying exporters would represent about 4% of the 2,500-member proxy segment.
- At the assumed SME price, that equals BDT 3.6 million in annual recurring revenue.

This target must be tested against sales-cycle length, procurement requirements and willingness to pay.

## Key assumptions requiring validation

1. Export SMEs experience enough instruction-change volume to justify a dedicated tool.
2. The exporter is willing to pay rather than requiring the buyer or bank to pay.
3. BDT 3,000 per month is acceptable for the first segment.
4. Buyers will use a verification page or version reference before payment.
5. A separate approver exists in the target companies.
6. Exporters will accept an additional workflow instead of relying exclusively on email and calls.
7. Association, ERP or bank referral channels are practically available.

## Recommended validation threshold

Before claiming market validation, complete at least:

- 8 exporter interviews;
- 3 overseas buyer or accounts-payable interviews;
- 2 trade-finance or authorized-dealer interviews;
- 3 written pilot-interest statements; and
- 1 willingness-to-pay test with a specific proposed price.

## SDG contribution

PAYTWIN aligns most defensibly with **UN SDG Target 9.3**, which concerns small enterprises' access to financial services and integration into value chains and markets.

Proposed pilot indicators:

- percentage of payment-instruction changes independently approved;
- percentage of buyer transactions checked against the active version;
- number of obsolete-version references identified before payment;
- median time from proposed change to approval or rejection;
- percentage of instruction changes with a complete audit record; and
- number of SME exporters and overseas buyers actively using the workflow.

PAYTWIN should not claim to have reduced fraud until a properly designed pilot measures an outcome attributable to the product.

## Round 1 conclusion

The strongest evidence is not a speculative fraud estimate. It is the direct fit between Bangladesh Bank's November 2026 guidance and PAYTWIN's workflow. The Round 1 pitch should position the product as a practical software layer that helps exporters operationalize independent verification while preserving human responsibility.
