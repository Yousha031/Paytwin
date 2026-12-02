# PAYTWIN Round 1 Positioning

Last updated: 2 December 2026

This document defines the competition category, planned AI contribution and SDG measurement language that PAYTWIN should use consistently in its AetherMind deck, video, README and submission form.

## Recommended category

**Industry and Enterprise Automation**

### Why this category is the strongest fit

PAYTWIN is not a lender, credit-scoring product, microfinance platform or consumer payment service. Its core function is an enterprise control workflow for export companies:

- managing versions of payment instructions;
- separating requester and approver responsibilities;
- comparing proposed and approved records;
- giving an overseas buyer a controlled verification view; and
- recording an audit history of enterprise actions.

The AetherMind rulebook's Industry and Enterprise Automation category explicitly discusses slow paperwork, rule checks and automatic document information extraction. PAYTWIN's planned document-extraction feature extends that exact direction into an export-payment control workflow.

### Submission wording

> **Category:** Industry and Enterprise Automation  
> **Product:** PAYTWIN — a version-controlled approval and buyer-verification layer for payment-instruction changes in Bangladesh's export trade.

### Why not Microfinance and Financial Inclusion

PAYTWIN concerns payment information, but it does not provide microcredit, assess borrower eligibility, manage loan repayments or directly expand access to a financial product. Calling it a microfinance solution would weaken category fit and invite questions the prototype is not designed to answer.

## Problem-solution logic

### Root problem

Export payment instructions may be exchanged through fragmented documents, email and messaging channels. When details change, participants can struggle to identify which version is current and whether a separate person approved it.

### Official Bangladesh relevance

Bangladesh Bank's FEPD-1 Circular Letter No. 22, dated 16 November 2026, identifies manipulated export documents and fraudulent payment-instruction changes as risks. It advises independent verification through previously established contact channels.

PAYTWIN does not replace that independent contact channel. It provides the version record and approval evidence that makes the verification process more consistent and traceable.

### Solution chain

1. An exporter requester proposes a new version.
2. PAYTWIN shows all changed fields against the active version.
3. A separate user approves or rejects the proposal.
4. Approval activates the new version and supersedes the old version.
5. A buyer checks whether a transaction refers to the active version.
6. Obsolete or unrecognized versions require revalidation.
7. Every action appears in a readable audit history.

## Planned AI contribution

Functional AI must only be implemented during the permitted build phase beginning 11 December 2026 at 12:00 PM.

### AI job to be done

Reduce manual transcription and comparison work when payment instructions arrive in unstructured invoices, letters or documents.

### Proposed pipeline

1. **Document intake** — an authorized exporter user uploads a fictional or properly authorized invoice/payment-instruction document.
2. **OCR and layout extraction** — a document model identifies text and layout regions in Bangla or English.
3. **Field structuring** — the system extracts candidate beneficiary, bank, branch, account, SWIFT/BIC and currency values into a typed schema.
4. **Normalization** — deterministic logic normalizes spaces, casing and common SWIFT/account formatting without changing semantic values.
5. **Version comparison** — deterministic rules compare extracted values with the active approved instruction.
6. **Confidence handling** — low-confidence fields and material differences are visibly flagged.
7. **Human correction** — the requester confirms or corrects every extracted field before submitting a proposed version.
8. **Separate approval** — a different authorized human reviews and makes the final decision.
9. **Audit event** — the system records the extraction confidence, human corrections and approval outcome.

### Why this is meaningful AI

- It processes unstructured export documents rather than sending a generic prompt to a chatbot.
- Its output feeds a domain-specific version-comparison workflow.
- Deterministic validation and role controls constrain the model.
- Human corrections create measurable extraction-quality data.
- The model assists with data entry and discrepancy discovery; it does not make the financial decision.

### AI evaluation plan

Use a small, fictional and anonymized evaluation set containing varied layouts.

| Measure | Definition | Initial target hypothesis |
|---|---|---:|
| Field exact-match rate | Correctly extracted fields divided by labelled fields | At least 90% on the demo set |
| Material-change recall | Changed bank/SWIFT/account fields correctly flagged | 100% on the demo set |
| Low-confidence coverage | Incorrect fields visibly flagged as uncertain | At least 90% |
| Human correction rate | Extracted fields edited before submission | Measure; do not pre-claim |
| Review time | Time required with and without assisted extraction | Measure during pilot |

Targets are build hypotheses, not current product results.

### AI safety boundaries

PAYTWIN AI must never:

- approve or reject an instruction change;
- verify ownership of a bank account;
- declare a document authentic;
- declare a payment safe or fraud-free;
- block or execute a payment; or
- train on real confidential documents without authorization and appropriate controls.

## SDG positioning

### Primary alignment

**UN SDG Target 9.3** — increase small-scale enterprises' access to financial services and their integration into value chains and markets.

### Causal wording

> PAYTWIN supports small exporters' participation in international value chains by improving the consistency, traceability and buyer visibility of payment-instruction verification.

The product's immediate output is process discipline and version visibility. Reduced fraud or increased export revenue would be downstream outcomes requiring a properly designed pilot; they must not be claimed at Round 1.

### Pilot indicators

Use these three primary indicators consistently:

1. **Separate-approval coverage** — percentage of payment-instruction changes decided by someone other than the requester.
2. **Buyer-check coverage** — percentage of in-scope buyer transactions checked against the active instruction version before payment.
3. **Obsolete-version detections** — number and percentage of checks where a transaction refers to a superseded or unrecognized version.

Secondary operational indicators:

- median time from proposed change to decision;
- percentage of changes with complete audit history;
- document-field correction rate; and
- active SME exporters and overseas buyer organizations.

### Pilot measurement design

At the start of a pilot, record the current verification method and typical approval time. During the pilot, collect only workflow events needed for the indicators. Compare the pilot period with the baseline while acknowledging that the sample is small and not proof of fraud reduction.

## Claims guide

### Safe claims

- "Shows which payment-instruction version is currently approved."
- "Prevents a requester from approving their own proposed change in the demonstrated workflow."
- "Tells the buyer when the entered version requires revalidation."
- "Creates a readable history of actions in the prototype."
- "Designed to support the independent-verification process recommended by Bangladesh Bank."

### Claims to avoid

- "Prevents payment fraud."
- "Guarantees the bank details are authentic."
- "Verifies bank-account ownership."
- "Makes international payments secure."
- "Uses AI to detect fraud."
- "Complies with every banking regulation."

## Rubric contribution

| Round 1 criterion | How this positioning improves the submission |
|---|---|
| Problem and solution fit — 30% | Connects a current Bangladesh Bank concern to a focused enterprise workflow |
| Market and audience — 25% | Identifies exporter operations, finance approvers and buyer accounts-payable teams |
| Business and scalability — 20% | Supports an exporter-paid B2B SaaS model and association-led distribution |
| Technical feasibility — 15% | Separates a working frontend flow from a realistic 10-day backend/OCR build plan |
| SDG — 10% | Uses Target 9.3 with measurable process indicators and careful causal language |

## Slide-ready summary

> PAYTWIN is an Industry and Enterprise Automation product for Bangladeshi exporters. It creates one controlled record for payment-instruction versions: a requester proposes a change, a separate person decides, and the overseas buyer checks whether a transaction references the current version. During the permitted build phase, human-reviewed OCR will extract candidate payment fields from documents and highlight differences, while deterministic controls and separate approval retain human responsibility. PAYTWIN supports SDG Target 9.3 by helping small exporters use more traceable verification processes when participating in international value chains.
