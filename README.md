# PAYTWIN

PAYTWIN is a frontend-only Round 1 prototype for AetherMind 2026. It demonstrates how Bangladeshi exporters and their overseas buyers could verify payment-instruction changes before payment.

- **AetherMind category:** Industry and Enterprise Automation
- **Primary SDG alignment:** UN SDG Target 9.3

## AetherMind 2026 Round 1 links

- **Live prototype:** [https://paytwin.vercel.app](https://paytwin.vercel.app)
- **Pitch deck:** [PAYTWIN AetherMind 2026 Round 1 deck](https://drive.google.com/file/d/1YKzpgilbxyfFxqiUUlyRoeSXwRhe7gcm/view)
- **Public repository:** [https://github.com/Yousha031/Paytwin](https://github.com/Yousha031/Paytwin)

The public video-pitch link will be added after the final video has been uploaded. The official submission form will still contain all four required links separately.

## Problem

Payment instructions can change after an invoice is issued. When changes are shared through fragmented communication channels, an overseas buyer may not know which version is currently approved.

## Prototype flow

1. An exporter requester starts with approved instruction `PAY-001 / V01`.
2. The requester submits a proposed change as `V02`.
3. PAYTWIN highlights changed fields between V01 and V02.
4. A separate approver approves or rejects V02. The requester cannot approve their own request.
5. An overseas buyer enters the version shown on a transaction.
6. PAYTWIN compares it with the current approved version and reports whether revalidation is required.
7. Each demo action appears in the audit history.

## Demo roles

- **Exporter requester:** can submit a change but cannot approve it.
- **Separate approver:** can approve or reject a pending change but cannot create it.
- **Overseas buyer:** can compare a transaction's version with the current approved record.

## Run locally

Requirements: Node.js and npm.

```bash
npm install
npm run dev
```

Open the local URL printed by Vite, normally `http://localhost:5173`.

Create a production build with:

```bash
npm run build
```

## Technology

- React
- Vite
- CSS
- Browser-local demo state only

## Round 1 scope and limitations

This repository currently contains only a static frontend prototype and documentation, as permitted for the AetherMind 2026 preliminary round.

- All names, account details and transaction references are fictional sample data.
- There is no backend, database, authentication or persistent storage.
- No bank or bank-account ownership is verified.
- PAYTWIN does not block payments or claim that a transaction is fraud-free.
- The AppLink SMS section is a placeholder. No SMS is sent.
- No functional AI, external API or bank integration is included at this stage.

## Future build-phase direction

After the competition's permitted build phase begins, the proposed architecture may add role-based authentication, persistent version records, an audit database and human-reviewed AI-assisted document field extraction. OCR/document intelligence would extract candidate bank, branch, account, SWIFT/BIC and currency fields from authorized documents. Deterministic logic would compare those fields with the active version, while low-confidence values and changes remain subject to requester confirmation and separate human approval. AI would not approve changes, verify ownership, declare authenticity or make fraud claims.

## SDG alignment

PAYTWIN is proposed under SDG Target 9.3. It supports small exporters' participation in international value chains by improving the consistency, traceability and buyer visibility of payment-instruction verification.

Primary pilot indicators are:

- the percentage of instruction changes decided by someone other than the requester;
- the percentage of in-scope buyer transactions checked against the active version; and
- the number and percentage of checks that identify a superseded or unrecognized version.

PAYTWIN does not claim that the prototype has reduced fraud or increased export revenue.

## Market research and business model

The repository includes an evidence-based Round 1 research pack:

- [Market research and business model](docs/market-research-and-business-model.md) — Bangladesh-specific problem evidence, target customers, alternatives, pricing hypotheses, bottom-up market sizing, unit economics and validation assumptions.
- [Customer discovery kit](docs/customer-discovery-kit.md) — ethical interview outreach, role-specific questions, an evidence table and safe pitch wording.
- [Round 1 positioning](docs/round-1-positioning.md) — category rationale, planned AI architecture, evaluation boundaries, SDG causality, pilot indicators and competition-safe claims.

The commercial figures in these documents are labelled hypotheses. PAYTWIN does not claim completed customer validation until genuine interviews and pilot commitments are recorded.

## AI and external-tool disclosure

OpenAI Codex assisted with prototype code, interface copy, repository documentation and submission review. Anthropic Claude assisted with pitch-deck drafting and presentation design. The prototype does not contain a functional AI feature. No AI-generated images, audio or video are included in this repository.

## License

This project is available under the MIT License. See [LICENSE](LICENSE).
