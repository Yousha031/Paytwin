# Frontend status after remediation

## Run

From this folder, run `npm ci` and `npm run dev`, then open http://localhost:5174. Choose **Explore frontend demo**. The connected demo starts with PAY-001 / V01 and keeps its fictional workflow in memory until reload. Menu opens navigation. The demo actor selector exercises requester, independent approver and buyer views.

Use the default live environment mode for this connected demo. The older `VITE_API_MODE=fixtures` mode opens isolated response/scenario examples. Production builds reject fixture mode and exclude both demo implementations.

## Work delivered

- Isolated package installation with the parent-project dependency removed.
- Shared frontend demo state for proposals, authorization, acceptance, denial, rejection, expiry and two-party recovery.
- Linked dashboard, instruction history, source review, transaction, notification and audit screens.
- Original source text and superseded instruction details retained for review.
- Transaction creation, switching, editing, rebinding and company attestations, with decimal-string amounts.
- Authorization invalidates transaction attestations, advances the epoch and starts a hold. Recovery leaves attestations invalidated.
- Distinct simulated actors enforce requester self-approval restrictions inside the demo.
- In-memory read status survives navigation. Audit events use action times and actors.
- Explicit production workspace sign-in/setup states. Shared identity survives navigation between account and workspace views, with sign-out clearing it.
- Loading, empty and retryable dashboard error previews.
- Expandable navigation with keyboard focus restoration, responsive comparison tables and reduced-motion support.
- Self-hosted DM Sans. Skiper UI navigation link and Vengeance UI heading animation adapted from reviewed public sources. Notices are in THIRD_PARTY_NOTICES.md.

## Test commands

```powershell
npm run test:model
npm test
npm run build
npm run test:production
npm run test:baseline
```

Tests use the installed Microsoft Edge executable on this Windows machine. Browser test servers use ports 5174, 4174 and 5175. The auth tests intercept provider and API responses and use fictional credentials. Staging account checks remain separate.

Screenshots and local performance observations are in test-evidence. Automated accessibility checks cover all seven connected demo routes at 390px with reduced motion, plus the production welcome page. Keyboard checks cover menu activation, Escape and focus restoration. These checks cover specified interactions and complement further assistive-technology and device testing.

The final verification run passed 10 frontend browser tests, six model tests, one production browser test and one original-prototype browser test. The existing repository's five API/database tests also passed. Initial failures in comparison-table keyboard access and animated-heading ARIA were corrected and checked again.

## Dependencies still outstanding

Person 1 must publish canonical OpenAPI and fixtures and provide a running backend and seeded test accounts. Generated API types, real polling/pagination, extraction provenance IDs, writes and live permissions can then be integrated against the actual schema. Real delivery status and audit persistence also depend on those services.

Animmaster Lib requires permitted component source and applicable license terms. The public catalog did not provide either during review. That third integration remains open. Existing notices document the two integrations delivered.

The original Round 1 deployment commit requires verification from Vercel's source record. The original local application launch was browser-tested, but an authenticated Vercel deployment-history record was unavailable.

Core production JavaScript is about 134 KB gzip. The optional heading animation is a separate approximately 53 KB gzip chunk. Local browser timings use headless Edge without throttling and do not establish field performance or a 60fps guarantee.

OpenAI Codex assisted with code, documentation and tests. Exact dependency versions are recorded in package-lock.json.
