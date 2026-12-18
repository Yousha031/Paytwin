# Frontend integration handoff

The remediation status and current run/test instructions are in [FRONTEND_STATUS.md](FRONTEND_STATUS.md). The original findings below predate the connected frontend demo and browser checks.

Prepared on 18 December 2026 for Person 1.

## Delivery status

The workspace includes Supabase sign-in and a frontend API adapter. Dashboard, instructions, extraction review, decision recovery, transactions, notifications and audit screens are development fixture previews. Final integration and acceptance remain pending.

Branch is `codex/person2-workspace`. Base is `5d494562b99a30bafedf35f6e1c0e6d20f4eec04`. Workspace files currently await a delivery commit. Person 1 owns integration.

## Verification performed

| Check | Result |
|---|---|
| Workspace TypeScript and production build | Passed |
| Existing repository tests | 5 passed; these cover existing API/schema code |
| Initial workspace JavaScript | 132.78 KB gzip, within the plan's 250 KB target |
| Fixture production exclusion | Verified during module checks |
| Production fixture-mode rejection | Verified during Module 2 |
| Identity parser and 401/403 adapter checks | Passed locally |
| Protected tracked files | No diff from branch base |
| Live two-account end-to-end checks | Pending |
| Browser keyboard/mobile/reduced-motion screenshots | Pending |
| LCP, CLS and motion performance | Pending |

## Run and integrate

From `apps/workspace`, run `npm ci`. Fill ignored `.env.local` using `.env.example`, then run `npm run dev`. Development port is 5174.

For fixture previews, set `VITE_API_MODE=fixtures` before starting Vite. Routes include `/#/app`, `/#/app/instructions`, `/#/app/review-email`, `/#/app/changes/demo`, `/#/app/transactions/demo`, `/#/app/notifications`, and `/#/app/audit`. Read toggles and confirmation previews are local UI state.

For live authentication, use `VITE_API_MODE=live` and the trusted `VITE_API_BASE_URL`. Person 1 reports localhost port 8000 and CORS permission for localhost port 5174. A remote teammate's localhost address requires a locally running backend or a shared staging URL.

## Remaining integration work

1. Publish canonical OpenAPI and fixtures, record their commit, generate frontend types and validate fixture responses.
2. Connect relationship and transaction reads, pagination and live polling. Replace the example refresh hook with real reads.
3. Connect email extraction and proposal submission with source evidence, extraction IDs, reviewed corrections and manual fallback.
4. Connect decisions, recovery, rebind and attestations with server revisions, fingerprints, epochs and idempotency keys.
5. Connect notifications and audit reads, persist read state and verify delivery status responses.
6. Verify sign-in, logout, expiry, denied access and company isolation using seeded exporter and buyer browser sessions.
7. Verify authorization, agreement, denial, expiry, conflict, revalidation and two-party recovery on staging.
8. Integrate actual permitted components from all three required UI libraries and add source/license notices. Current bridge and styles are original workspace code.
9. Capture desktop, mobile and reduced-motion screenshots and check keyboard access and performance.
10. Verify the candidate Round 1 SHA against the original Vercel deployment, review the workspace diff, and deliver a clean frontend commit.

## Disclosures

Frontend code and documentation were created with OpenAI Codex assistance. Current direct dependencies are React, React DOM, Supabase JavaScript SDK, Vite, TypeScript, Tailwind CSS and the Tailwind Vite plugin. Exact installed versions are recorded in the workspace lockfile. The three requested visual libraries still require actual integration and attribution.

Live workflow acceptance requires both the frontend and Person 1's services. Fixture previews demonstrate screen behavior and require independent live verification.
