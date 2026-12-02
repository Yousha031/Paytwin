# PAYTWIN

PAYTWIN is a frontend-only Round 1 prototype for AetherMind 2026. It demonstrates how Bangladeshi exporters and their overseas buyers could verify payment-instruction changes before payment.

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

After the competition's permitted build phase begins, the proposed architecture may add role-based authentication, persistent version records, an audit database and human-reviewed AI-assisted document field extraction. AI would assist with structuring proposed changes; it would not approve changes, verify ownership or make fraud claims.

## SDG alignment

PAYTWIN is proposed under SDG Target 9.3: supporting small enterprises' access to financial services and integration into value chains and markets. Proposed pilot measures include the percentage of payment instructions checked before payment, obsolete-version references identified and median change-approval time.

## Market research and business model

The repository includes an evidence-based Round 1 research pack:

- [Market research and business model](docs/market-research-and-business-model.md) — Bangladesh-specific problem evidence, target customers, alternatives, pricing hypotheses, bottom-up market sizing, unit economics and validation assumptions.
- [Customer discovery kit](docs/customer-discovery-kit.md) — ethical interview outreach, role-specific questions, an evidence table and safe pitch wording.

The commercial figures in these documents are labelled hypotheses. PAYTWIN does not claim completed customer validation until genuine interviews and pilot commitments are recorded.

## AI and external-tool disclosure

OpenAI Codex assisted with prototype code, interface copy and repository documentation. The prototype does not contain a functional AI feature. No AI-generated images, audio or video are included in this repository.

## License

This project is available under the MIT License. See [LICENSE](LICENSE).

