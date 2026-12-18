# PAYTWIN | Person 2 frontend implementation

The [current frontend status](FRONTEND_STATUS.md) records remediation, test commands and remaining dependencies. The [completion audit](AUDIT.md) preserves the earlier findings.

This module map organizes the TWINPAY source plan reproduced below. M08 retains its source number. Other IDs are local planning labels. Check boxes represent acceptance, including staging verification.

## Work order

| Module | Deliverable | Evidence needed to close |
|---|---|---|
| M01 | Isolated Vite workspace and baseline inventory | Local setup verified. Submission SHA and visual comparison pending. See [baseline verification](#baseline-verification). |
| M02 | Contract adapter and development fixtures | Frontend adapter and provisional examples available. Canonical schema, generated types and fixture validation await Person 1's contract. |
| M03 | Supabase sign-in and session lifecycle | Frontend reads the company and role from GET /me. Two-account browser verification awaits seeded test accounts and a running backend. |
| M04 | Relationship dashboard and instructions | Fixture views available. Live relationship reads, server-authorized actions and refresh verification await the shared contract. |
| M05 | Email review and proposed changes | Fixture screen includes source evidence, corrections, comparison and manual fallback. Live extraction, provenance IDs and submission await the API contract. |
| M06 | Bilateral decision and recovery | Fixture previews cover authorization, acceptance, denial, rejection, expiry, conflict and recovery. Live decisions and two-party enforcement await the API contract. |
| M07 | Transaction detail and revalidation | Fixture previews cover both attestations, revalidation, hold, conflict and payment states. Live actions and server validation await the shared API contract. |
| M08 | Solarpunk design and motion across all eight routes | Shared styling, bridge, two licensed integrations, self-hosted font and browser checks delivered. Animmaster source/license remains pending. |
| M09 | Notifications and audit | Fixture inbox includes unread filtering, local read toggles, delivery distinctions and review links. Chronological audit preview available. Server persistence, pagination and live refresh await the contract. |
| M10 | Staging and handoff | Local checks and [handoff report](HANDOFF.md) prepared. Live acceptance, browser evidence and delivery commit remain pending. |

Start M01 and visual trials in parallel. M02 gates data integration for M03–M07 and M09. M10 requires live services. Follow the full command preconditions, tests, deadlines and handoff checklist below.

## Local setup

From this folder run `npm ci`, then `npm run dev`. Open http://localhost:5174. Run `npm run build` for type checking and bundling. Root port 5173 remains separate.

Set VITE_SUPABASE_URL and VITE_SUPABASE_PUBLISHABLE_KEY in ignored .env.local. Set VITE_API_BASE_URL only to the trusted Person 1 backend. Restart Vite after edits. Never add a service key or database password. Use seeded test accounts only.

Base checked against origin/main on Dec 18 at `5d494562b99a30bafedf35f6e1c0e6d20f4eec04`. This does not verify the original submission SHA. No contracts/v1 snapshot at this commit. The initial shell stops at the identity boundary. A successful bundle alone is insufficient for release.

## Baseline verification

The Round 1 deployment is [paytwin.vercel.app](https://paytwin.vercel.app). Its root Vite entry serves the welcome screen and opens the original demo from the same application. The demo includes exporter, approver and buyer views, theme switching and demo reset. The original app uses React with JSX and npm. Its build command is `npm run build` from the repository root.

The new React and TypeScript workspace has its own Vite entry, lockfile and styles. Its development URL is http://localhost:5174. Both production builds passed from the current checkout. The new production preview returned HTTP 200 for its HTML and JavaScript bundle on port 4174. Git reported no changes to tracked files relative to the branch base, and the workspace environment file is ignored.

| Manifest check | Result |
|---|---|
| Exact match | `src/main.jsx`, `src/styles.css` |
| Match after converting line endings to CRLF | `index.html`, `package-lock.json`, all three listed Round 1 documents |
| Still differs after checking LF and CRLF | Root `README.md` and `package.json` |

The baseline release gate remains open. Confirm the submitted commit SHA from the submission or Vercel deployment record, reconcile the two remaining manifest differences against that commit, and compare browser screenshots and demo interactions. The current build and HTTP checks establish local isolation. Browser behavior and the deployed baseline still require verification.

## Frontend API adapter and fixture preview

`src/api/client.ts` attaches the sign-in token, sends caller-provided idempotency keys on writes, and normalizes API and FastAPI validation errors. Callers supply a response decoder. Keep the same idempotency key when retrying the same write. The sign-in screen uses this adapter for `GET /me`.

Run the development examples from this folder in PowerShell.

```powershell
$env:VITE_API_MODE = 'fixtures'
npm run dev
```

Open http://localhost:5174 and choose a response example. Stop the server and run `Remove-Item Env:VITE_API_MODE` to return to the normal app. The fixture preview is development-only and the build rejects fixture mode.

The default development mode provides **Explore frontend demo** with shared workflow state. The older fixture mode offers isolated examples. Live refresh and authority come from the backend once the canonical response shapes are available.

The examples are provisional UI data derived from the plan. When Person 1 publishes `contracts/v1/openapi.json` and `contracts/v1/fixtures/`, record that commit SHA, generate frontend types under `src/api/`, validate the shared fixtures against the schema, and use those responses to wire the workflow screens. The contract and backend are Person 1's responsibility.

## Frontend authentication

Person 1 reports that the local FastAPI origin is `http://localhost:8000` and its CORS configuration allows `http://localhost:5174`. Use that origin as `VITE_API_BASE_URL` when FastAPI runs on the same computer as the browser. The deployment and seeded accounts are pending. The frontend validates the reported `GET /me` fields `id`, `organization_id`, `organization_type`, and `display_name`.

Use `.env.example` as the list of local settings and place actual values in ignored `.env.local`. Set `VITE_API_BASE_URL` to the trusted FastAPI staging origin, restart Vite, then open `http://localhost:5174/#/login`. Browser reload clears the in-memory session. Navigating between overview and sign-in within the app retains it. Sign-in calls Supabase first and sends the session token to FastAPI `GET /me`. The access-denied view handles 403, while 401 returns to sign-in.

For staging acceptance, sign in with the seeded exporter and buyer in separate browser profiles. Verify that `GET /me` identifies the expected company and role, that a 401 prompts fresh sign-in, and that a 403 displays the access-denied view. Verify logout and reload in each profile. Canonical identity fields and seeded access are required for these checks. No workflow action should replay after sign-in.

## Full source plan

# TWINPAY — Person 2: Frontend, UI Libraries ও Client Workflow

**Prepared:** 17 December 2026 · Asia/Dhaka  
**Role:** Frontend/UI owner; Person 1 final integration/merge owner  
**Companion:** [Person 1 plan](TWINPAY_Person_1_Backend_Integration_Plan.md)  
**Source:** `TWINPAY_Aethermind_Implementation_Plan_FINAL.md` v3.0; source file unchanged।

## Verified Existing Repository — Compatibility Baseline

**Repository:** https://github.com/Yousha031/Paytwin.git  
**Local path:** `D:\brac hackathon\Paytwin`  
**Inspected HEAD:** `a6be3e291b5b7fd40b31b0b676fd3d057c71ac4d`  
**Observed status:** clean working tree during read-only inspection on 17 December 2026। HEAD আগের submitted commit কি না user record দিয়ে confirm করতে হবে; inspected HEAD-কে verified submission SHA বলা হয়নি।

Observed structure: React + Vite, JavaScript JSX; `index.html` → `src/main.jsx`; global `src/styles.css`; npm `package-lock.json`; scripts `dev`, `build`, `preview`; no existing TypeScript setup observed in package.json। Frontend currently browser-local state; no backend/Auth/database in inspected source। Build/browser runtime এখনও এই task-এ run করা হয়নি; visual compatibility verified নয়।

### Non-negotiable baseline protection

- Existing brand **PAYTWIN** preserve; document name TWINPAY হলেও automatic UI/repo rename নয়।
- Existing `index.html`, `src/main.jsx`, `src/styles.css`, README ও Round 1 docs overwrite/restructure নয়। Any necessary shared config adjustment additive ও reviewed।
- Submitted flow has **Exporter requester → Separate approver → Overseas buyer version check**। New two-representative workspace changes that security model; it does **not** preserve same-company independent approval।
- Existing flow must stay intact; two-representative implementation separate experimental/working build-phase workspace। এটিকে earlier three-role flow-এর equivalent বা unchanged approval policy বলা যাবে না। User যদি earlier plan-এর behavioral policy-ও identical চান, two-representative model conflict resolved না হওয়া পর্যন্ত সেই policy replacement করবে না।
- Existing legacy page includes an SMS placeholder। Baseline archive-এ সেটি untouched; নতুন workspace email/in-app ব্যবহার করবে, SMS feature claim বা activation নয়।
- Market/business/positioning docs preserve; নতুন build-phase notes আলাদা file, historical claims rewrite নয়।

### Repo-specific extension strategy — Final Isolation Decision

নতুন working frontend হবে independent subproject **`apps/workspace/`**: নিজস্ব `package.json`, `package-lock.json`, `index.html`, Vite/TypeScript/Tailwind config ও `src/`। Existing root npm project-কে workspace monorepo-তে convert নয়; root build configuration বা entry বদলাবে না। Backend `backend/`-এ আলাদা Python service। New frontend root-directory deployment হবে `apps/workspace`; original deployment root/settings অপরিবর্তিত।

Original `/` ও launch-demo interaction original app-এই থাকবে। নতুন app separate preview URL-এ চলবে; nested app-এর `/`, `/login`, `/app` route original root app-এর route নয়। No new root `workspace.html`, root router, root package/lockfile বা global CSS edits। Hash routing (`/#/app/...`) use করলে host rewrites ছাড়া deep-link reload সম্ভব; actual existing library choice অনুযায়ী configure ও test।

Person 2 নতুন app-এর dependencies/lockfile/config-এর sole owner; Person 1 ওই files সরাসরি edit নয়, fix request পাঠাবে। Person 1 backend/deploy integration own করবে। Separate app একই repository-তে **additive directory**, submitted frontend replacement নয়। Existing JSX mass-convert নয়; TypeScript only new app। Three library styles new bundle-এ সীমাবদ্ধ।

**Behavioral boundary:** তিন-role legacy flow, self-approval prohibition, Buyer version check, audit/reset ও theme interaction unchanged। New two-representative workspace separate extension; same-company requester/approver separation-এর equivalent বলা যাবে না। এই plan legacy approval policy migrate/replace করার authorization দেয় না।

## Parallel-work Audit — Corrected Plan

**Assessment:** আগের division যথেষ্ট conflict-safe ছিল না। Critical fixes এখন explicit: independent frontend subproject, protected root files, single writer per path, canonical contract, staging reset ownership, separate deployment, unchanged legacy behavioral tests। এগুলো planning safeguards; future code merge conflict-free হওয়ার guarantee নয়।

| Finding | Resolution |
|---|---|
| Root package/lockfile two owners | Root files protected; Person 2 owns nested app manifest/lock |
| Workspace entry/route contradictory | Independent `apps/workspace` + separate URL; no root multi-page entry |
| Contract two copies drift | Person 1 canonical `contracts/v1`; Person 2 generated consumer |
| Person 2 blocked by backend setup | Freeze fixtures first; isolated mock mode with explicit release gate |
| Shared staging resets break other teammate | Person 1 sole migration/reset owner; coordinated window |
| Two-role model overwrites submitted promise | Legacy three-role frontend unchanged; extension labelled separately |
| Parent module screen paths imply root replacement | Paths refer only new app deployment; legacy routes untouched |
| Person 1 owns too much work | Incremental backend milestones; frontend owner independently handles setup, dependencies and browser tests; no optional scope before P0 |

**Workload caveat:** Backend/domain/AI/email remains heavier than UI in risk and integration effort। Daily small endpoint handoff ও early provider test দরকার। Person 2 core UI complete হলে backend-owned file edit না করে extra test cases/repro/evidence দিতে পারে। Person 1-only integration procedure companion file-এ নির্ধারিত।

### Protected Baseline SHA-256 Manifest

Read-only snapshot on 17 December 2026; exact submitted SHA এখনও user submission record দিয়ে confirm করতে হবে। Integration-এর আগে actual protected files নিচের byte hashes match করতে হবে। Existing user changes নতুন করে ধরা পড়লে overwrite নয়; investigate এবং approved baseline record আলাদা করো।

```json
{
  "index.html": "a19274aea5fb71ce74b611fcc7eb6ca9ed68e268efdf887715f2051346a59a6d",
  "src/main.jsx": "a3383c92eafbea63d151ec64c66a8b746334f717b41325f4474b2e7437db5dfa",
  "src/styles.css": "9e8c0116f8079bf5d1967e45378cfa2a873c236600b82666be1063dcdae33e17",
  "package.json": "badaa4a3a769e2e7e31ac38ef43ef1cfa1b6e3f12e3dac55ffec09d5eb4300a8",
  "package-lock.json": "5c6f6e99769b6afa21d8fedd26a46ddb0b50a8ec234bd8c0728a1a939d3d0659",
  "README.md": "32f7e1b55fb9d6221b8665b54137f771f3037970bca44ead9e8d230fcca41044",
  "docs/round-1-positioning.md": "d5051b2f3b5eccbd4e55e5281499bcf65ab594fc36446e275d3bf29d09c68bbe",
  "docs/market-research-and-business-model.md": "27668107d4d1d5b72bfcfbec1c57dc9713ee6d7a91df068ee00dbf1a83d72936",
  "docs/customer-discovery-kit.md": "bdd87f0dddce1b63099e14655710afc2210eef017144dd97ffe84ce2db031ac4"
}
```

Source hashes unchanged একটি necessary check; existing browser behavior এবং deployment settings preservation-ও required। এই audit-এ build/browser execution হয়নি।

## Shared Scope — আগের submission অপরিবর্তিত

এই দুটি file মূল final plan-এর additive task allocation; master plan বা আগের submission rewrite নয়। নতুন feature previous submitted frontend, route, section, wording ও existing interaction replace করবে না। Repository read-only inspection completed; verified observations নিচে দেওয়া আছে। Build/browser compatibility এখনও unverified; কোনো নতুন project scaffold চালিয়ে existing project overwrite নয়।

**Baseline gate**

- Existing submission commit SHA, deployed URL, route list, screenshots, current framework/package manager, build command ও current behavior record করো।
- Clean clone/worktree-এ existing build run করে baseline result note; existing failure-কে new regression থেকে আলাদা করো।
- Submitted commit immutable reference হিসেবে রাখো; no history rewrite, force-push, repo recreation বা old commit backdating।
- Existing frontend framework বজায় রাখো। Master-এর Vite layout example বাধ্যতামূলক migration নয়; repo Next.js হলে Next.js-ই রাখো।
- Default submitted experience unchanged; new workspace separate preview URL from `apps/workspace`। Existing navigation থেকে automatic redirect/link insertion নয়।
- Existing global CSS, root layout, navigation, hero বা public page wholesale replace নয়। Modernized solarpunk tokens ও library CSS new workspace root-এর অধীনে scope করো; component/global-style leakage test করো।
- New deployment private/preview থাকবে যতক্ষণ regression checks pass না করে; legacy deployment configuration untouched। Rollback only new deployment disable/revert; legacy files নয়।
- Prior submitted plan-এর wording/features না বদলিয়ে নতুন functionality extension হিসেবে implement করো। Contradiction পেলে compatibility note লিখে existing behavior preserve করো; unresolved conflict-এ affected change merge নয়, independent task চালিয়ে যাও।
- Root lockfile/config protected; new app own lock/config। Legacy protected file change count zero এবং behavioral regression zero—দুটিই release gate।

### Mandatory product requirements

Two independent representatives; real Supabase persistence; FastAPI-enforced permission; AI email extraction + evidence + human correction; deterministic diff; exact-version agreement; epoch-bound transaction confirmation; revalidation; two-party keep-current recovery; email **and** in-app notification; audit timeline; modernized solarpunk lightweight CSS 3D; Animmaster Lib, Skiper UI ও Vengeance UI প্রত্যেকটির actual permitted integration। Simple email/password login mandatory; authenticator-based MFA prototype scope-এর বাইরে। Money transfer, bank ownership verification, real KYC ও public onboarding out of scope।

### Ownership map — Single Writer Per Path

| Path / responsibility | Sole writer | Other teammate |
|---|---|---|
| `backend/**`, backend lockfile/migrations/tests, Auth seeds | Person 1 | Report contract/backend issues only |
| `contracts/v1/**`: OpenAPI, JSON fixtures, schema changelog | Person 1 | Person 2 read-only consumer |
| `apps/workspace/**`: frontend source, configs, package + lockfile, generated client, UI tests | Person 2 | Person 1 requests fixes; no concurrent edits |
| `deploy/**`, `scripts/integration/**`, `docs/build-phase/integration/**` | Person 1 | Handoff information only |
| `docs/build-phase/frontend/**`, library manifest and UI evidence | Person 2 | Review only |
| `docs/build-phase/backend/**`, AI/email/backend evaluation | Person 1 | Provide sample cases via handoff |
| Existing root source/package/config/README/old docs | **Neither: protected baseline** | No change under this plan |
| Final branch integration/deployment | Person 1 only | Person 2 delivers reviewed SHA |

Root `.gitignore` editing নয়; new app/backend scoped `.gitignore` নিজ নিজ owner রাখবে। Root `node_modules`, `dist`, backend cache বা secrets accidentally stage নয়; explicit path staging এবং staged diff review mandatory। Existing LICENSE untouched; new component license notices `apps/workspace/THIRD_PARTY_NOTICES.md`, build-phase disclosures new docs।

### Contract Discipline ও Parallel Startup Gate

- দুই file-এর নিচের Shared Contract একই starting snapshot। Implementation-এর canonical copy `contracts/v1/openapi.json` ও `contracts/v1/fixtures/`; **Person 1 single writer**। Person 2 copies হাতে edit না করে generated client নিজ owned app path-এ রাখবে।
- Before both start: common base SHA record, contract commit SHA ও fixture schema freeze; Person 1 contract+fixture snapshot আগে দেয়; health/Auth/read response implementation এরপর চলবে। Person 2 contract snapshot পেলে backend/Auth service ready হওয়ার অপেক্ষা ছাড়াই fixture mode-এ full UI state build করতে পারে।
- Endpoint behavior change হলে Person 1 changelog + updated fixtures publish; Person 2 acknowledge করে adapter update করবে। Unacknowledged breaking response change নয়; additive compatible change preferred।
- Person 2 frontend test mock handler নিজের app path-এ own করে; canonical JSON fixtures read-only। Fixture mode development-only visible indicator; release build requires live API and mock disabled।
- Shared hosted database migrations/reset **Person 1 only**। Person 2 local fixtures own করবে; shared staging data reset দরকার হলে request, নিজে script চালাবে না।
- Distinct local directories/worktrees + branches; same worktree-তে simultaneous checkout/edit নয়। Backend port 8000, new frontend 5174; existing app usual 5173। Local URLs উদাহরণ, actual free ports confirm।
- Person 1 publishes `API_BASE_URL`, Auth public URL/key, approved preview origin and secure identity handoff। Secrets Person 1 backend only; docs-এ credentials নয়।
- Handshake blockers: framework/contract/Auth config না পেলে isolated layouts/library trials continue; wrong assumptions দিয়ে conflicting implementation নয়।

### Shared Authentication Policy — Email ও Password Only

- Prototype-এর working workspace-এ Supabase Auth **email + password login mandatory**; দুটি independent seeded account, একটি Exporter ও একটি Buyer।
- Authenticator app, TOTP, QR enrollment, OTP challenge এবং MFA step-up **prototype scope-এর বাইরে**; এগুলো P1 task-ও নয়। Login বা action-এর পরে extra authenticator screen থাকবে না।
- Sensitive authorize/accept/attest action-এ exact details ও explicit confirmation dialog থাকবে। Dialog নিজে authentication factor নয়; existing valid authenticated session এবং server permissions required। No AAL2/step-up requirement on prototype endpoints।
- FastAPI signature/issuer/audience/expiry verify করবে; active membership, exact version, revision/epoch ও allowed action enforce করবে। Session expired হলে login page, successful sign-in-এর পরে details fresh reload; approval automatic replay নয়।
- Password Supabase Auth SDK-তে HTTPS দিয়ে submit; custom database/log/fixture-এ plaintext password store নয়। Login error generic; double-submit guard; logout clears session state। Credentials public repo/docs-এ নয়।
- Public signup/password-recovery UI scope-এর বাইরে; seeded account provisioning Person 1। Provider recovery configuration review করে documented restriction রাখো; external reset route disabled প্রমাণ ছাড়া disabled claim নয়।
- Email/password এবং cross-company acceptance account compromise eliminate করে না। Notification email বা confirmation dialog-কে MFA/independent identity verification বলা যাবে না।
- এই policy শুধু নতুন workspace-এর জন্য; submitted frontend-এর role selector ও requester → separate approver → Buyer flow অপরিবর্তিত।

## Shared Contract v1 — Freeze before independent coding

এটি দুই file-এ একই contract। Person 1 API schema/fixtures publish করবে, Person 2 প্রথমে contract fixture দিয়ে UI তৈরি করবে। Fixture development tool; final delivery working backend ব্যবহার করবে। API change হলে Person 1 schema version/changelog update করে দুই teammate acknowledge করার পরে implementation বদলাবে।

- Business requests: Bearer token; actor/org server verified। No client role toggle authority।
- UUID IDs, ISO-8601 UTC timestamps, decimal amount JSON string, bank identifier string preserving zeros।
- Mutation header `Idempotency-Key`; body fields নিচের Command Preconditions section অনুযায়ী endpoint-specific। Server issued version/fingerprint/revision values check করবে; new proposal fingerprint server computes।
- Relationship response: `id`, `agreed_version`, `pending_change`, `review_hold`, `hold_reason`, `agreement_epoch`, `revision`, `allowed_actions`। No fake current status from local state।
- Change response: `id`, `relationship_id`, `base_version_id`, `proposed_version`, `status`, `expires_at`, `revision`, `diff`, `decisions`, `allowed_actions`।
- Extraction response: `id`, `status`, nullable `fields`, per-field `evidence` quote/offset, `missing_fields`, `ambiguities`, model/prompt metadata। UI original extraction ও corrections আলাদা রাখবে। Request creation carries extraction reference + reviewed corrected details।
- Transaction response: invoice/amount/currency, `revision`, `payment_state`, `instruction_version`, `attestations`, `agreement_epoch`, server `validation` with `status`, `reasons`, `checked_at`।
- Request status: `AWAITING_EXPORTER_AUTHORIZATION`, `AWAITING_BUYER_ACCEPTANCE`, `AGREED`, `DENIED`, `REJECTED`, `EXPIRED`, `CANCELLED`।
- Confirmation status: `DRAFT`, `AWAITING_CONFIRMATIONS`, `BOTH_PARTIES_CONFIRMED`, `REVALIDATION_REQUIRED`, `REVIEW_HOLD`। Payment state separate: `UNPAID`, `INITIATED`, `PAID_REPORTED`।
- Errors: `{ "error": { "code": "STALE_REVISION", "message": "...", "field_errors": {} } }`; 401 login, 403 denied, 409 reload/review, 422 field validation, 429 bounded retry, 503 dependency/manual fallback। Pydantic default validation errors adapter দিয়ে same envelope-এ map করো।
- `GET /me`; `GET /relationships/{id}`; `POST /extractions`; `POST /relationships/{id}/changes`; `GET /changes/{id}`; change action endpoints `/authorize`, `/deny`, `/accept`, `/reject`; `POST /relationships/{id}/keep-current-confirmations`।
- `POST /transactions`; `GET /transactions/{id}`; `PATCH /transactions/{id}`; transaction endpoints `/rebind`, `/attestations`, `/validation`; `GET /notifications`; `PATCH /notifications/{id}`; `GET /relationships/{id}/audit`।
- Workspace loading-এর জন্য `GET /relationships` এবং `GET /relationships/{id}/transactions` paginated read endpoints যোগ করো, অথবা existing compatible equivalent freeze করো। Contract fixture-এ actual seeded IDs থাকবে; unrelated tenant data leak নয়।
- Contract fixtures: pending report, authorized change, agreed v2, hold, expired, denied, transaction stale/confirmed, AI unavailable, mail queued/failed, 401/403/409। Secrets fixture-এ নয়।

### Command Preconditions ও Missing-read Contracts

- Create change: `expected_relationship_revision` + exact base version; proposed fingerprint backend computes and returns। First submission-এ client unknown fingerprint mandatory নয়।
- Authorize/deny/accept/reject: `expected_request_revision`, proposed version id/fingerprint; applicable current relationship revision check under lock।
- Keep-current: exact current agreed version/fingerprint + `expected_agreement_epoch` + `expected_relationship_revision`।
- Attest/rebind/edit: expected transaction revision; attest includes selected instruction fingerprint/current epoch। First client creates no server-authoritative fingerprint।
- Reads use `{items: [...], next_cursor: null}`; single reads documented envelope in canonical OpenAPI। Notifications list unread count included; audit scoped by relationship।
- Email status UI needs `GET /changes/{id}` response `notification_summary` with safe aggregate `queued/provider_accepted/failed`; provider credentials/full recipient address withheld। Inbox actual receipt verified externally, not inferred।
- Extraction submission: `extraction_run_id`, `reviewed_fields`; server validates ownership, source evidence and corrected data; no trust in arbitrary source IDs।

### Cross-layer invariant

Exporter authorization নতুন review hold শুরু করলে epoch **একবার** বাড়বে। Buyer report alone hold তৈরি করবে না। Rejected/expired authorized change-এ automatic hold clear নয়। Keep-current exact version+epoch-এ দুই organization-এর fresh decision চাইবে। Hold clear হলেও পুরোনো transaction attestation revive হবে না। Confirmation validates current transaction revision + exact instruction fingerprint + current epoch; initiated/paid transaction edit/rebind blocked।

## Person 2-owned Files ও Boundaries

Existing root project protected। Independent `apps/workspace` subproject-এ build; root frontend replace নয়। New workspace components/routes, scoped style tokens, API client wrapper, contract-driven types/fixtures, browser/component tests তোমার ownership। Backend business logic, SQL migration, worker, API response semantics Person 1-এর ownership।

Root router/config/dependency edits forbidden under this plan; new app equivalents Person 2 owns। Existing landing page redesign এই task নয়। New workspace solarpunk design আগের submission UI-তে leak করবে না।

## Person 2 Execution Order

### P2-A — Baseline inspection ও isolated workspace

- Submitted route/layout/screenshots ও existing framework/build verify; Person 1-এর সঙ্গে baseline map।
- `apps/workspace` independent entry, package/lock/config create; separate preview URL। Public original entry/navigation/content untouched।
- Person 1 contract fixtures নিয়ে UI skeleton; mock state only development mode indicator সহ। Final app real backend-এ চলবে।
- First day তিন official library-এর actual component source, permitted redistribution, dependencies এবং compatibility trial; manifest draft। এক library blocked হলে Person 1-কে আগেই জানাও।

### P2-B — Auth ও data-driven screens

- New workspace-এ Supabase email/password login form: labelled Email ও Password, submit/loading/error, logout। Auth client wrapper reuse যেখানে compatible; identity `GET /me` থেকে; UI selector identity authority নয়। No authenticator enrollment, QR, OTP বা MFA challenge screen।
- Two browser profiles email/password login; 401 → sign-in ও fresh details review; pending approval auto-submit নয়। 403 no-access view। Password public source/fixture-এ নয়।
- Dashboard: pending action, current agreed version, review hold, stale transaction count।
- Email review: original text, extracted fields, evidence highlight, missing/ambiguous warnings, editable corrections, deterministic diff।
- Instruction decision: exact before/after, immutable proposal, expiry, actor decisions, permitted actions।
- Transaction: invoice/amount/currency, selected version, attestation state, validation checked_at/reasons।
- Keep-current recovery form: exact current version+epoch প্রদর্শন; two distinct confirmations; stale/hold state honest।
- Audit timeline ও notifications drawer; standalone extra pages optional।

### P2-C — UI interactions ও API integration

- Buttons backend `allowed_actions` reflect করবে, কিন্তু backend checks always final।
- Submission double-click guard; idempotency key intentional retry-তে reuse, materially different action-এ new key।
- Action-in-flight state; success server response/refetch-এর পরে। No optimistic accepted/confirmed badge।
- 409-এ latest state reload করে user-কে review করতে বলো; silently repeat approval নয়।
- Expiry countdown informative; server authoritative। Bank details stable/monospace; account digit animation নয়।
- Bounded 3–5s polling + focus refetch; hidden tab pause। Notification read state server persist।
- AI outage-এ manual entry; raw extracted/corrected value provenance preserve। No fake confidence percentage।
- Email status queued/provider accepted/failed আলাদা; sent status-কে inbox received বলো না। Backend worker Person 1।

### P2-D — Required visual integrations ও accessibility

নীচের M08 requirements implement করো। Each library one small actual usage; extras বাদ দেওয়া যাবে, required integrations নয়। Scoped component styles existing page-এ global selectors inject করছে কি না inspect।

### Module M08 — Modernized Solarpunk UI ও Lightweight 3D Motion

**Goal:** Warm, optimistic, precise financial workspace—botanical geometry, daylight surfaces, copper details এবং restrained 3D depth। Solarpunk visual style নিজে environmental impact-এর evidence নয়।

#### Design tokens

| Token | Proposed value / use |
|---|---|
| Canvas | `#F5F3E8` warm ivory |
| Surface | `#FFFEF8` readable cards |
| Primary ink | `#183B32` deep forest |
| Primary action | `#245C45` botanical green |
| Secondary surface | `#E5EBDD` pale sage |
| Accent | `#A95732` copper; contrast validate |
| Decorative glow | `#D8EDAB` pale lime; background only |
| Warning / danger | semantic amber / red + icon + explicit text |
| Shape | 16–24px card radius; 10–12px control radius |
| Typography | self-hosted Latin sans + Bengali font if needed; financial identifiers monospace |

Final palette contrast measure করে adjust করতে হবে। Financial numbers ও bank details low-contrast sage text-এ নয়।

#### Main visual: Twin Agreement Bridge

Exporter ও Buyer-এর দুটি shallow 3D card একটি version tile-এর সঙ্গে connected থাকবে। Pending-এ connection incomplete, accepted-এ bridge complete, revalidation-এ old tile পিছিয়ে amber review marker দেখাবে। Flat accessible label একই state বলবে।

CSS perspective/transforms ও SVG connector দিয়ে preferred implementation; full 3D scene প্রয়োজন নেই। এটি landing hero ও ছোট relationship overview-তে ব্যবহার হবে। Confirmation form tilt/rotate করবে না।

#### Requested library mapping

| Library | Planned use | Integration boundary |
|---|---|---|
| Animmaster Lib | ছোট hero depth/parallax treatment বা restrained SVG reveal | এক isolated visual; exact compatible source/license verify করে select |
| Skiper UI | compact expanding action card / tabs / notification interaction | accessible standard DOM; selected free/permitted component; attribution preserve |
| Vengeance UI | subtle hero heading entrance এবং tactile secondary CTA/card accent | typography once on entry; bank details বা destructive action moving নয় |

User-এর “Animaster / skipper / uivengence” request-এর verified official identities হলো Animmaster Lib, Skiper UI ও Vengeance UI। [S2–S5]

**Library selection procedure:** প্রতিটি official catalog থেকে এক candidate → source/dependency/license review → Vite compatibility trial → local wrapper → token mapping → reduced-motion test → attribution entry। Exact component ID বা npm package অনুমান করে install নয়।

P0-তে Twin Agreement Bridge এবং তিন library-এর প্রত্যেকটির অন্তত একটি actual, permitted, visible integration mandatory। Source URL, component/file, license, dependencies, screenshot ও usage path integration manifest-এ থাকবে। Access/license বাধা হলে same library থেকে accessible permitted alternative বেছে নাও। Original CSS fallback runtime recovery দিতে পারে; তা missing library requirement fulfil করে না। সব তিন integration না হলে requirement incomplete হিসেবে report করতে হবে; automatic substitution বা silent scope downgrade নয়।

#### Animation budget

- Core engine হিসেবে একটি compatible Motion/Framer Motion version deduplicate; GSAP শুধু selected component-এ অপরিহার্য হলে lazy chunk।
- CSS 3D preferred; Three.js/WebGL P0 dependency নয়। Optional WebGL হলে single lazy canvas, no postprocessing, pixel ratio cap, offscreen/hidden tab pause ও static fallback।
- Hero float: 6–10 second gentle cycle, max 6px travel; pointer tilt max 4 degrees; touch-এ tilt disabled।
- UI transitions 160–240ms; success transition max 400ms; action result animation শেষ হওয়ার অপেক্ষা করবে না।
- No scroll hijacking, custom cursor, full-screen preloader, perpetual table animation বা animated account digits।
- `prefers-reduced-motion` → remove parallax/float/layout travel; keep state text and instant transitions।
- Essential form data plain DOM; decorative layer `aria-hidden`, pointer events disabled।
- Measure initial authenticated-route JS target ≤250 KB gzip excluding optional lazy visual chunk; target budget, guarantee নয়। Baseline bundle measure করে excess dependencies trim।
- Target LCP ≤2.5s, CLS ≤0.1 on declared test setup; desktop motion target 60fps। Mobile/reduced mode must remain responsive even if visual simplified।

#### Screen map — New App Only

সব route নতুন app-এর own origin/hash router-এর logical path; original site paths নয়।

| Route | Main content |
|---|---|
| `/` | concise problem, Twin Agreement Bridge, sign-in CTA |
| `/login` | real login, company identity context |
| `/app` | action-required list, agreed version, affected transaction count |
| `/app/review-email` | source email + extracted editable fields + diff |
| `/app/changes/:id` | state stepper, exact diff, role-specific decisions |
| `/app/instructions` | current agreement, pending state, version history |
| `/app/transactions/:id` | invoice, amount, version, two attestations, current status |
| `/app/notifications` | unread/read notifications and links |

Dashboard information priority: **What needs my action? → Which version is agreed? → Which transaction needs review?**

#### Acceptance criteria

- [ ] Animmaster Lib, Skiper UI ও Vengeance UI: প্রত্যেকটির actual component usage, source/license notice ও reduced-motion behavior verified।
- [ ] 1366×768 projector view এবং 390px mobile view usable।
- [ ] Keyboard navigation, visible focus, modal focus trap/restore ও explicit field labels।
- [ ] Status color-এর পাশাপাশি text/icon আছে; review screen font ≥16px।
- [ ] Reduced-motion screenshot-এ সব state readable।
- [ ] Long beneficiary name/account, empty/loading/error/expired/409 states designed।
- [ ] Two sessions-এর data আলাদা; no frontend role toggle impersonation।

## Frontend-specific Test Matrix

| Check | Expected |
|---|---|
| Existing routes / old page screenshots | baseline preserved; known prior differences documented |
| Empty/loading/error/expired/hold | honest state, actionable feedback |
| Buyer action menu | no Exporter-only action shown; backend still verifies |
| Pending to agreed | server-driven update; refresh persists |
| Epoch changed | previous confirmation stale, even same v1 after recovery |
| Missing / ambiguous AI fields | user review required; no fabricated values |
| AI unavailable | manual input works |
| 401/403/409 | email/password sign-in/access/review handling; no silent acceptance |
| Login scope | email/password form only; no authenticator setup/OTP step |
| Notification | unread/read persist; registered entity link works |
| Three UI libraries | actual visible use + source/license/manifest |
| Reduced motion / keyboard / mobile | no blocked action or unreadable financial details |

Browser E2E fixtures দিয়ে শুরু করা যাবে; handoff-এর আগে live staging backend-এ denial/agreement/revalidation/keep-current run করতে হবে। Person 1 core rule tests own করবে; frontend test দিয়ে backend authorization proof দাবি নয়।

## Person 2 Delivery Checklist — Person 1-এর জন্য

**Final integration ও merge instructions শুধু Person 1-এর file-এ আছে। এখানে তোমার own work delivery requirements।**

- [ ] Own frontend task branch-এর clean commit SHA ও changed-file list।
- [ ] Existing repo run/build/typecheck/test commands ও outcomes।
- [ ] Nested app dependency versions ও lockfile included; protected root files zero diff; no backend migration edits।
- [ ] Screenshots: unchanged submitted routes + isolated new workspace desktop/mobile/reduced-motion।
- [ ] UI integration manifest: library, official source URL, component/file, usage path, license/attribution, dependencies, screenshot।
- [ ] OpenAPI/contract version used, any requested contract change explicitly listed।
- [ ] Fixture/live backend switch location; final release live API mode evidence।
- [ ] Missing/untested functionality and known issues clearly listed।
- [ ] Email/password login/logout tested; no authenticator/OTP UI; session-expiry action requires fresh review।
- [ ] No backend schema edits or unilateral API semantics change।
- [ ] No main-branch merge, force push বা old submission rewrite।

## Remaining Schedule — Parallel with Person 1

| Date | Person 2 delivery | Can start without live backend? |
|---|---|---|
| Dec 17 | baseline UI inventory, workspace isolation, contracts, three-library source trials, Auth shell | yes: fixtures and actual library trials |
| Dec 18 | review/decision/transaction/recovery screens + API client | fixtures first; live endpoints connect as handed off |
| Dec 19 | all three integrations, accessibility/performance, browser tests | live backend required for integrated behavior |
| Dec 20 | frontend fixes, regression evidence and handoff | Person 1 coordinates combined verification |

Dates targets; no assumed Dec 16 completion। Person 1 backend delay হলে fixtures দিয়ে UI continue করো; fake flow final কাজ হিসেবে report নয়। Exact submitted SHA বা behavioral policy unresolved থাকলে public route redesign নয়, isolated workspace component work চালিয়ে যাও।

## Completion Gate

Frontend complete মানে existing submission regression-free, new workspace real API-connected, all three UI libraries actually used, email review/notification/keep-current/revalidation state correctly rendered, scoped solarpunk + lightweight 3D + accessibility verified। Final combined integration owner Person 1।

## Reference Sources

 ও Verification Notes

Links checked on 16 December 2026. Competition-এর organizer updates এবং নির্বাচিত component-এর latest terms implementation-এর সময় পুনরায় check করতে হবে। Library availability/source-access-কে blanket open-source permission ধরে নেওয়া যাবে না।

- **[S1]** [Aethermind Official Rulebook](https://media.aethermind.bracucc.org/Aethermind%202026%20Official%20Rulebook.pdf), Sections 5–7; [Official site](https://aethermind.bracucc.org/)। Rulebook-derived facts: rubric, build/reuse/commit/freeze and disclosure constraints।
- **[S2]** [Animmaster Lib official catalog](https://animmasterlib.dev/) — verified identity ও available animation categories; exact component/license selection pending।
- **[S3]** [Skiper UI official quick start](https://skiper-ui.com/docs/quick-start) — component registry, dependencies, free-use attribution; [Terms](https://www.skiper-ui.com/docs/terms-of-service) ও selected component redistribution terms review required। Unrelated similarly named mirrors ব্যবহার নয়।
- **[S4]** [Vengeance UI official site](https://www.vengenceui.com/) — animation catalog; [components](https://www.vengenceui.com/components)।
- **[S5]** [Vengeance UI official repository](https://github.com/Ashutoshx11/VengeanceUI) — exact component source/license implementation-এর আগে review।
- **[S6]** [UN SDG Goal 9, Target 9.3](https://sdgs.un.org/goals/goal9) — value-chain integration-এর supporting alignment; prototype KPI official SDG indicator নয়।

### Final implementation principle

প্রথমে exact state ও shared agreement সঠিক করো; তারপর AI দিয়ে input review সহজ করো; শেষে solarpunk 3D motion দিয়ে সেই agreement-এর পরিবর্তন দৃশ্যমান করো। প্রতিটি visual decision core workflow বোঝাতে সাহায্য করবে।
