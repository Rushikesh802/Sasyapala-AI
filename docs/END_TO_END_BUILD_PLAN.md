# SASYAPĀLA AI — End-to-End Phased Build Plan

**Status:** Execution checklist derived from the [system architecture](./SASYAPALA_AI_SYSTEM_ARCHITECTURE.md)
**Product target:** Marathi-first agricultural assistant for a deliberately limited Maharashtra pilot
**MVP modalities:** Grounded text, crop-health image classification, and opt-in real-time voice
**Planning rule:** A phase is complete only when its exit gate is met; unchecked items are not implied to be done.

## Current starting point

The repository is an early scaffold: a small FastAPI app and an LLM initialization module exist under `backend/`; the frontend has no visible implementation yet. The architecture describes the target system, not functionality already delivered. Preserve useful existing work while evolving toward the target structure incrementally. Do not claim agricultural coverage, model accuracy, or production readiness before the relevant evaluation and expert sign-off.

## Build sequence

```text
Phase 0 Discovery and safety decisions
  → Phase 1 Repository and service foundation
  → Phase 2 Identity, persistence, and API contracts
  → Phase 3 Marathi text assistant and curated RAG
  → Phase 4 Farmer-facing text experience
  → Phase 5 Image classification
  → Phase 6 Realtime voice
  → Phase 7 Field pilot and production readiness
  → Phase 8 Optional integrations and post-MVP expansion
```

Phases 5 and 6 depend on the shared API, safety, persistence, and evaluation foundations. Do not start a later phase by weakening an earlier phase's privacy, evidence, or release gates.

## Beginner's step-by-step path

You do not need to understand the whole architecture before you start. Build one small, working piece at a time. Finish each step and check its result before moving on. Keep the [system architecture](./SASYAPALA_AI_SYSTEM_ARCHITECTURE.md) as the long-term design reference; this section is the practical learning path. When you reach implementation, follow the later [exact file, class, function, and API build order](#exact-file-class-function-and-api-build-order).

### Step 1 — Prepare your computer

Install:

- [x] Visual Studio Code and its Python extension.
- [x] Python 3.12 or 3.13. The backend requires Python `>=3.12,<3.14`.
- [x] Git.
- [x] `uv`, the Python project/dependency tool. Follow the [official uv installation guide](https://docs.astral.sh/uv/getting-started/installation/).

Open the project folder in VS Code. Open **Terminal → New Terminal** and check the tools:

```powershell
py --version
git --version
uv --version
```

If a command is not recognized, install that tool first and reopen the VS Code terminal.

### Step 2 — Start the existing backend

In the VS Code terminal, run:

```powershell
cd "C:\Users\ptlru\Desktop\FDE\PROJECTS\Sasyapala-AI\backend"
uv sync
uv run uvicorn backend.main:app --reload
```

`uv sync` creates/updates the project's local Python environment from `pyproject.toml` and `uv.lock`. `uv run` runs a command using that environment. Keep this terminal open while the server is running.

Open `http://127.0.0.1:8000/docs` in your browser. This is FastAPI's interactive API page. Try `GET /health`, then try `POST /chat` with a query. To stop the server, return to its terminal and press **Ctrl+C**.

**What exists now:** `/chat` is only a hello-world demonstration; it does not call the language model or provide agricultural advice. The model setup in the repository is not yet a complete chat workflow. Do not treat current responses as real advice.

**Done when:** The server starts without an error, `/docs` loads, and you can call the health and demo chat endpoints.

### Step 3 — Learn the minimum concepts as you use them

You can learn these gradually; you do not need to study them all first:

| Term | Simple meaning in this project |
|---|---|
| Backend | Python code that receives requests and applies application rules. |
| Frontend | The farmer-facing website/app in `frontend/`. |
| API / endpoint | A named way for the frontend to ask the backend to do something, such as `/v1/conversations`. |
| Request / response | The data sent to an endpoint and the result it returns. |
| Database | Durable storage for conversations, messages, and approved source records. |
| RAG | Finding relevant approved documents first, then asking the language model to answer from that evidence. |
| Embedding / vector search | A way to find text with similar meaning, even when the exact words differ. |
| Worker | A separate background process for slower work such as image classification. |
| Test | A repeatable check that the code still behaves as expected after a change. |
| Staging / production | A safe pre-release environment / the real service used by pilot users. |

### Step 4 — Make one small change at a time

For every task in the phases below:

1. Read the task and identify the one expected behavior.
2. Make the smallest change that provides that behavior; avoid adding unrelated features.
3. Start the server and try the behavior in `/docs` or the frontend.
4. Run the tests and checks added for that feature. Once Phase 1 adds pytest, the usual backend test command is `uv run pytest` from `backend/`.
5. In a second terminal, inspect your changes with `git status --short` and `git diff --check`.
6. If the check fails, fix it before starting another task. Save completed work in small Git commits so you can return to a known-good point.

Never put API keys, passwords, private farmer data, or real uploaded images in source code, Git commits, screenshots, or sample tests. Use fake data while learning.

### Step 5 — Decide what the first pilot is allowed to do

Complete Phase 0 before building real agricultural answers. With an agronomist or agricultural extension expert, choose one small pilot scope, approved information sources, Marathi terminology, uncertain-answer behavior, and a human escalation contact. Record decisions rather than guessing. Until this is approved, use only clearly marked synthetic/demo content.

**Done when:** You can explain who the first user is, which crops/locations are in scope, what sources answers may use, and when the assistant must not answer.

### Step 6 — Make the backend reliable

Complete Phase 1. Organize settings, API routes, health checks, errors, logging, and tests. Do not reorganize every folder just because the architecture diagram contains it; add structure when a feature needs it.

**Check your result:** The app starts from the documented command, invalid requests return understandable errors, health endpoints work, and tests pass.

### Step 7 — Save conversations safely

Complete Phase 2. First agree on whether the pilot uses accounts or a constrained anonymous session. Then add the database, migrations, conversation/message records, consent, and ownership checks. A migration is a versioned database change that can be applied predictably.

**Check your result:** A conversation survives an API restart; one user/session cannot read another's conversation; a test verifies deletion behavior.

### Step 8 — Build a grounded text answer

Complete Phase 3. Start with one approved Marathi source and a small set of reviewed example questions. Build retrieval and citations before expanding the corpus. Add the language-model call behind a backend provider adapter and keep its API key in a local environment file that Git ignores.

**Check your result:** The response cites the retrieved source, identifies when evidence is missing, and asks for clarification or abstains instead of inventing facts. Have an agronomist review answers before using real farmer questions.

### Step 9 — Let a person use it in a browser

Complete Phase 4. Build the simplest mobile-friendly text screen: type a question, submit it to the backend, show the answer, and show its citations or uncertainty. Connect the screen to the API contract rather than putting model keys or agricultural rules in frontend code.

**Check your result:** You can ask a test question from the browser and see the backend response, sources, loading state, and a useful error if the server is unavailable.

### Step 10 — Add image classification

Complete Phase 5 only after the text workflow and approved image taxonomy exist. Use licensed/consented, agronomist-labeled images; test on held-out examples. Implement private uploads and image checks before connecting a classifier.

**Check your result:** A supported image can return a carefully worded possible match; blurry, unsupported, or uncertain images request a retake or expert help. It must not claim a guaranteed diagnosis.

### Step 11 — Add voice

Complete Phase 6 only after text answers are safe and usable. Start with a provider experiment and consented Marathi audio samples, then implement the streaming connection, transcript display, interruption, and text fallback.

**Check your result:** A user can speak, see what was understood, interrupt spoken output, and continue by text if speech services fail. Raw audio is not retained by default.

### Step 12 — Pilot before calling it complete

Complete Phase 7 with a small, supervised group. Deploy to staging first, test privacy/security and outages, review quality with agronomists, and prepare rollback before production. Record user feedback only under the approved consent process.

**Check your result:** Pilot targets from Phase 0 are measured and met, limitations are visible, an expert escalation path works, and the team can restore/roll back the service.

### Step 13 — Expand carefully

Treat Phase 8 as optional. Add weather/market integrations, more languages, more crops, or advanced vision only when each has an approved data source, owner, evaluation, safety review, and rollback plan.

## Beginner checkpoints

- **First success:** Existing API runs locally and can be called from `/docs`.
- **First working slice:** One test question goes from browser → backend → safe response → browser.
- **First useful MVP:** The text answer is grounded in approved Marathi sources and cites them.
- **Expanded MVP:** Image and voice each pass their own data, privacy, and field-evaluation gates.
- **Pilot-ready:** Agronomist review, privacy/security checks, operations, and rollback are complete.

## Phase 0 — Discovery, product scope, and safety

**Outcome:** A small, testable pilot scope and documented decisions for data, safety, providers, and evaluation.

- [ ] Select pilot districts, crops, growth stages, and the initial supported image classes with local agronomists.
- [ ] Define what the assistant must refuse, clarify, or escalate, including severe symptoms, uncertain image results, and pesticide/chemical questions.
- [ ] Identify the extension/KVK escalation path and agree on how users will be directed to human help.
- [ ] Approve the initial Marathi agricultural terminology glossary and language-review process.
- [ ] Inventory candidate guidance sources; confirm licensing, permitted use, provenance, update owner, and expiry/review policy for each.
- [ ] Decide whether MVP includes user accounts or a constrained anonymous pilot; define consent and ownership rules accordingly.
- [ ] Decide data retention/deletion periods for transcripts, images, voice transcripts, traces, and backups; raw audio remains ephemeral by default.
- [ ] Benchmark candidate LLM, embedding, ASR, TTS, translation, and hosting providers for Marathi quality, latency, cost, data handling, availability, and terms.
- [ ] Decide whether weather, mandi prices, or government schemes are in MVP. If included, name approved providers and freshness requirements; otherwise defer them.
- [ ] Set measurable pilot targets for answer quality, citations, image abstention, voice quality, latency, availability, and per-user cost.
- [ ] Create a risk register and source/data cards; record unresolved decisions and accountable owners.

**Exit gate:** Agronomist-approved pilot scope, licensed source plan, consent/retention decisions, escalation policy, provider shortlist, and evaluation plan are documented. Do not proceed to live farmer advice without approved content and safety policy.

## Phase 1 — Repository and service foundation

**Outcome:** A maintainable, testable backend foundation that can be run locally and safely configured.

- [ ] Reconcile the current `backend` package layout with the architecture's target modules; make changes incrementally and document any intentional naming differences.
- [ ] Add typed environment-backed configuration and a checked-in `.env.example` containing variable names only; fail clearly when required configuration is missing.
- [ ] Refactor app creation into a clear FastAPI entry point; mount versioned API routes under `/v1`.
- [ ] Implement `/health/live` and `/health/ready` with distinct process and dependency checks.
- [ ] Add request IDs, consistent API error responses, structured logs, and redaction for credentials, personal data, media URLs, and provider payloads.
- [ ] Establish shared request/response conventions, input size limits, timeouts, and API documentation.
- [ ] Add unit-test conventions and tests for configuration, errors, health routes, and redaction.
- [ ] Configure formatting, linting, type checking, and tests in local developer commands and CI.
- [ ] Add a local development setup for required services, without committing secrets or production data.
- [ ] Document setup, run, test, configuration, and troubleshooting steps in the repository README.

**Exit gate:** A new developer can configure and run the API, execute automated checks, and observe useful health/error behavior without needing undocumented secrets.

## Phase 2 — Identity, persistence, and API contracts

**Outcome:** Durable, ownership-checked conversation APIs with migrations and explicit privacy boundaries.

- [ ] Finalize API schemas for conversations, messages, citations, consent, and standard errors; publish example requests and responses.
- [ ] Implement PostgreSQL connection/session management, schema migrations, and repository boundaries.
- [ ] Create only the data models needed for the chosen pilot: users or anonymous sessions, consents, conversations, messages, sources, and deletion jobs.
- [ ] Implement authentication/session handling according to the Phase 0 account decision; never trust a client-supplied owner ID.
- [ ] Enforce authorization and ownership checks on every conversation, message, media, and deletion operation.
- [ ] Implement conversation creation and message persistence with idempotency for retried mutations.
- [ ] Define deletion semantics across database rows, media objects, caches, queues, traces, and backups; surface backup retention limits to users.
- [ ] Add database migration, ownership-isolation, idempotency, consent, and deletion tests.
- [ ] Add rate limits and request quotas at the API boundary; introduce Redis only where the selected feature requires shared ephemeral state.

**Exit gate:** API contracts are stable, migrations are repeatable, ownership tests prevent cross-user access, and consent/deletion behavior is documented and testable.

## Phase 3 — Marathi text assistant and curated RAG

**Outcome:** A text-only assistant that answers from reviewed evidence, cites sources, and abstains safely.

- [ ] Implement provider adapters for the chosen chat model and embeddings; keep credentials server-side and provider-specific details out of route handlers.
- [ ] Implement and test a small LangGraph workflow with explicit input validation, intent/context extraction, retrieval, answer composition, safety/evidence review, and respond/clarify/abstain outcomes.
- [ ] Create the approved-source registry with agency/owner, license, language, date, crop/region applicability, reviewer, expiry, and source location.
- [ ] Build repeatable ingestion for approved content: parse, preserve warnings/tables/units, chunk with stable provenance, embed, and publish versioned corpus releases.
- [ ] Benchmark multilingual embeddings and retrieval on agronomist-reviewed Marathi agricultural queries before selecting production settings.
- [ ] Add Pinecone behind a repository/adapter boundary; enforce filters for approved/current sources and relevant language, crop, region, and corpus release.
- [ ] Return citations with source title, agency, date, section/page, and public URL where available; never fabricate citations.
- [ ] Set evidence and relevance thresholds from evaluation. On weak or missing evidence, ask a clarifying question or abstain rather than inventing guidance.
- [ ] Add chemical-advice policy requiring applicable, reviewed sources and suitable safety context; otherwise escalate or decline specific recommendations.
- [ ] Add redacted LangSmith traces with workflow/model/corpus versions; verify no secrets, raw media, or unnecessary personal data are recorded.
- [ ] Create a versioned Marathi evaluation set and agronomist review rubric for factuality, relevance, citation support, uncertainty, and safe language.
- [ ] Add unit, integration, and regression tests for retrieval filters, stale sources, empty results, prompt injection in retrieved text, and provider failures.

**Exit gate:** A reviewed Marathi test set passes agreed quality and safety thresholds; every factual agricultural answer is supported by current approved evidence or clearly abstains. No live pilot until agronomists approve.

## Phase 4 — Farmer-facing text experience

**Outcome:** A usable, accessible text interface that supports the approved first pilot workflow.

- [ ] Choose and document the frontend stack and local run/test commands.
- [ ] Build a mobile-first Marathi chat interface for conversation history, message entry, progress, errors, and retry.
- [ ] Display citations and uncertainty/escalation messages clearly; do not present generated advice as a guaranteed diagnosis.
- [ ] Implement consent and language/context selection consistent with backend policy; do not collect farm/location details unless needed and consented.
- [ ] Add streaming/progress UX if supported by the backend contract, including cancel and connection-failure behavior.
- [ ] Provide accessible controls, readable typography, keyboard support, and a text fallback for every non-text interaction.
- [ ] Add frontend tests for core conversation flow, citation display, error states, consent, and mobile layouts.
- [ ] Run end-to-end tests against a local/staging backend using synthetic data.

**Exit gate:** A farmer can complete the approved text workflow on a low-end mobile viewport, understand the source and uncertainty of answers, and recover from common network/API failures.

## Phase 5 — Crop image classification

**Outcome:** A narrowly scoped image workflow that validates uploads, returns calibrated predictions or uncertainty, and never overstates diagnosis.

- [ ] Finalize a per-crop class taxonomy with agronomists, including `unknown/other`, unsupported crops, and referral conditions.
- [ ] Collect or license representative images with consent and source/label metadata; define reviewer agreement and adjudication.
- [ ] Create leakage-resistant train/validation/test splits by farm, source, capture session, and location; reserve district/device holdouts.
- [ ] Train and compare compact classifier baselines; version dataset, code, configuration, model, and evaluation report.
- [ ] Evaluate per-class precision/recall/F1, macro-F1, calibration, OOD rejection, subgroup performance, and inference latency; set thresholds with agronomists.
- [ ] Implement upload authorization with short-lived single-object URLs, private storage, size/type constraints, random object keys, and ownership checks.
- [ ] Validate bytes and decoded image under resource limits; normalize orientation, strip EXIF/location metadata, and reject corrupt or unsupported images.
- [ ] Run inference in an isolated worker/service; return model version, quality/OOD signals, ranked supported classes, and a clear abstention reason.
- [ ] Connect supported confident classes to approved label-specific guidance and citations; keep prediction distinct from advice.
- [ ] Implement media expiry and deletion across object storage, metadata, queues, and eligible traces.
- [ ] Add farmer-facing retake/context and expert-referral UX for uncertain results.
- [ ] Test malformed/oversized files, ownership, low quality, OOD, unsupported classes, worker failure, deletion, and model regressions.

**Exit gate:** Agronomists approve the limited taxonomy and thresholds from holdout evidence; uncertainty paths work; privacy/deletion checks pass; no unsupported class is described as a diagnosis.

## Phase 6 — Realtime Marathi voice

**Outcome:** An opt-in, interruptible voice experience with bounded streaming, transcript fallback, and privacy controls.

- [ ] Select and benchmark Marathi streaming ASR/TTS providers, including noise, dialect, code-switching, latency, cost, and data handling.
- [ ] Define and version the WebSocket protocol: session start, audio format, sequence numbers, partial/final transcripts, answer/audio chunks, citations, interruption, errors, and close codes.
- [ ] Implement authenticated voice sessions with consent, ownership checks, session limits, heartbeat, idle timeout, bounded frame sizes/buffers, and backpressure.
- [ ] Implement streaming ASR and end-of-turn detection; partial transcripts must not invoke tools or trigger advice.
- [ ] Send finalized utterances through the existing safe graph workflow; preserve transcript, locale, and canonical crop/region IDs according to consent policy.
- [ ] Implement streaming TTS for complete safe chunks and propagate cancellation immediately on interruption, disconnect, or invalidated output.
- [ ] Keep raw audio ephemeral by default; redact transcripts and provider details from logs/traces.
- [ ] Provide transcript display, transcript correction where feasible, reconnect behavior, and a text-only fallback.
- [ ] Evaluate Marathi WER/code-switching, comprehension, TTS clarity, interruption recovery, and end-to-end first-audio latency with consented field users.
- [ ] Test disconnects, duplicate/out-of-order frames, provider outages, cancellation, stale sessions, consent withdrawal, and resource exhaustion.

**Exit gate:** Voice is enabled only for an opt-in cohort after Marathi field evaluation and privacy review; users can interrupt, see transcripts, and continue by text when voice services fail.

## Phase 7 — Field pilot and production readiness

**Outcome:** A monitored, reversible, human-supervised pilot with operational and safety gates.

- [ ] Provision separate development, staging, and production environments, credentials, buckets, databases, vector indexes, and model/corpus releases.
- [ ] Containerize services with pinned dependencies, non-root runtime, health checks, and reproducible builds.
- [ ] Add CI gates for formatting, types, unit/integration/API/e2e tests, migrations, dependency/container scanning, secret detection, and model/data evaluation.
- [ ] Add infrastructure-as-code and documented deployment, migration, rollback, backup, restore, and incident procedures.
- [ ] Configure TLS, managed secrets, least privilege, encryption, quotas, provider timeouts, bounded retries, circuit breakers, and budget alerts.
- [ ] Add dashboards/alerts for error rates, latency, queue age, provider failures/spend, retrieval quality, abstention, safety events, and voice/image capacity.
- [ ] Verify trace/log redaction, consent, tenant isolation, upload abuse controls, deletion workflows, and vendor data-retention settings.
- [ ] Run load, resilience, security, and recovery exercises; test graceful degradation for database, vector store, LLM, speech, storage, and classifier outages.
- [ ] Conduct a supervised pilot with an agronomist escalation path and clear in-product limitations/contact information.
- [ ] Measure task success, answer correctness, citation relevance/freshness, unsafe/unsupported claims, image performance/abstention, voice quality, connectivity, latency, and cost.
- [ ] Review user feedback only under the approved consent and curation process; do not silently reuse uploads for model training.
- [ ] Hold a launch review; resolve critical issues, record accepted residual risks, and verify rollback before expanding users, districts, crops, or classes.

**Exit gate:** Security/privacy and agronomist sign-off is recorded, pilot metrics meet Phase 0 targets, critical incidents have tested runbooks, and rollback/restore has been exercised.

## Phase 8 — Optional integrations and post-MVP expansion

**Outcome:** Controlled expansion only when it has an approved use case, trusted data, and its own evaluation gate.

- [ ] If approved for MVP follow-up, add allowlisted, read-only MCP tools for specific weather/market/agricultural data providers with strict schemas, auth, timeouts, response caps, provenance, and freshness.
- [ ] Treat tool responses as untrusted evidence; test prompt injection, invalid units/dates, stale results, outages, and unauthorized tool requests.
- [ ] Add new languages only after language-specific source curation, glossary review, provider evaluation, and human testing.
- [ ] Expand crop/disease classes only with representative licensed data, agronomist-reviewed labels, holdout evaluation, calibration, and explicit release approval.
- [ ] Consider offline mode or detection/localization/severity only as separate product/model projects with distinct data, safety, and field-validation gates.
- [ ] Reassess cost, reliability, privacy, and quality before each expansion; retain provider adapters and a rollback path.

**Exit gate:** Every added integration, language, or model capability has a named owner, reviewed data, measurable evaluation criteria, user-facing limitations, and a rollback plan.

## Exact file, class, function, and API build order

This section turns the phase checklist into implementation tickets. Create only the files for the phase you are working on; the tree is the destination, not a requirement to create empty folders on day one.

### Decisions used for this file plan

- Backend package follows the architecture name `sasyapala` under `backend/src/sasyapala/`. The current code is under `backend/src/backend/`; migrate it deliberately, update `pyproject.toml` and run commands, and do not delete the old entry point until the new one runs and tests pass.
- The architecture does not select a frontend framework. For concrete frontend filenames below, use **Vite + React + TypeScript** as a provisional default. If another framework is selected, keep the same screens, API contracts, and tests but adapt the filenames.
- Choose either synchronous or asynchronous database/provider I/O in Phase 2 and use it consistently. Do not mix styles casually.
- Add external dependencies only in the phase that needs them, then update the lockfile and document the reason.

### Target folders to add gradually

```text
backend/
├── migrations/                         # database migration revisions
├── src/sasyapala/
│   ├── main.py
│   ├── core/{config,errors,logging,security}.py
│   ├── api/{router,dependencies,health,data}.py
│   ├── shared/{ids,schemas}.py
│   ├── database/{base,session,tables}.py
│   ├── chat/{router,schemas,service,prompts,repository}.py
│   ├── knowledge/{router,schemas,sources,ingestion,service,repository}.py
│   ├── workflows/{state,chat_flow}.py
│   ├── integrations/{llm,embeddings,vector_store,speech}.py
│   ├── vision/{router,schemas,service,classifier,repository}.py
│   ├── voice/{router,protocol,service,providers}.py
│   └── integrations/mcp/                   # add only if MCP tools are approved
└── tests/{unit,integration,api}/
frontend/
└── src/
    ├── main.tsx
    ├── App.tsx
    ├── api/{client,types}.ts
    ├── features/chat/{ChatPage,MessageList,MessageComposer,CitationList}.tsx
    ├── features/images/{ImageUpload,ImageResult}.tsx
    └── features/voice/{VoiceControls,Transcript}.tsx
ml/vision/
├── README.md
├── configs/
└── src/{dataset,train,evaluate,predict}.py
scripts/ingest_knowledge.py
docs/{decisions,data,runbooks}/
```

### Implementation sequence and task list

#### A. Make the service start cleanly

1. [ ] Create `backend/src/sasyapala/__init__.py` and `backend/src/sasyapala/main.py`.
   - Add `create_app() -> FastAPI`; set title/version and include the API router.
   - Keep module-level `app = create_app()` for the server command.
   - Update `[tool.uv.build-backend]` in `backend/pyproject.toml` to package `sasyapala`; update the README run command.
   - Test: importing `sasyapala.main:app` succeeds and the app starts.
2. [ ] Create `backend/src/sasyapala/core/config.py`.
   - Add `Settings` for environment-backed configuration and `get_settings()` for cached settings.
   - Include environment name, log level, database URL, and provider settings only when those services are introduced.
   - Test defaults, valid values, and clear errors for missing required production settings.
3. [ ] Create `backend/src/sasyapala/core/logging.py`.
   - Add `configure_logging()` and a shared redaction helper/filter.
   - Test that authorization headers, secrets, signed URLs, and configured personal fields are redacted.
4. [ ] Create `backend/src/sasyapala/core/errors.py`.
   - Define `ApplicationError` with stable `code`, safe user-facing `message`, HTTP status, and retryable flag.
   - Add `register_exception_handlers(app)` to return the architecture's JSON error shape and request ID.
   - Test known errors and unexpected errors without exposing stack traces to clients.
5. [ ] Create `backend/src/sasyapala/api/health.py` and mount it from `api/router.py`.
   - Implement `GET /health/live` (process is running) and `GET /health/ready` (required dependencies are usable).
   - Add API tests for status codes and response shape.
6. [ ] Create `backend/tests/unit/`, `backend/tests/api/`, and test configuration.
   - Add pytest as a development dependency, then run `uv run pytest` from `backend/`.
   - Add the first tests for app creation, health routes, configuration, and error handling.

**Checkpoint:** `uv run uvicorn sasyapala.main:app --reload` starts from `backend/`; `/docs` and health endpoints work; tests pass.

#### B. Define API schemas and safe request context

1. [ ] Create `backend/src/sasyapala/shared/ids.py`.
   - Define validated ID aliases/helpers for conversation, message, source, media, and analysis IDs; do not accept ownership IDs from untrusted request bodies.
2. [ ] Create `backend/src/sasyapala/api/dependencies.py`.
   - Add `get_request_id()` and, after Phase 2 identity is decided, `get_current_principal()`.
   - Add dependency providers for services only when they exist; do not construct provider clients inside route functions.
3. [ ] Create feature `schemas.py` files before feature routes.
   - Use Pydantic request/response models with field bounds, locale defaults, and explicit optional fields.
   - Test valid inputs, missing fields, oversized values, and unsupported locales.
4. [ ] Create `backend/src/sasyapala/api/router.py`.
   - Mount feature routers below `/v1`; health endpoints may remain at `/health`.
   - Test route registration and OpenAPI paths.

**Checkpoint:** API request and response shapes are written down and visible in `/docs` before frontend integration.

#### C. Add persistence before chat history

1. [ ] Choose database I/O style and add SQLAlchemy plus Alembic and the selected PostgreSQL driver to `backend/pyproject.toml`.
2. [ ] Create `database/base.py`, `database/session.py`, and `database/tables.py`.
   - Define `Base`, engine/session setup, and `get_db_session()`.
   - Add SQLAlchemy models incrementally: `Conversation`, `Message`, `Consent`, then `User` or the chosen anonymous-session table.
   - Use foreign keys, created/updated timestamps, indexes, and owner/actor IDs.
3. [ ] Add Alembic configuration and the initial migration under `backend/migrations/`.
   - Create and apply the migration locally; document how to create and roll back a development migration.
4. [ ] Create `chat/repository.py`.
   - Define `ConversationRepository.create()`, `get_owned()`, `list_messages()`, and `append_message()`.
   - Make each read/write ownership-scoped; repositories accept a database session rather than opening hidden global connections.
5. [ ] Create `core/security.py` only after deciding account/session behavior.
   - Implement the chosen principal/session verification and `get_current_principal()`.
   - Never treat a caller-provided `user_id` as proof of identity.
6. [ ] Add repository integration tests using a disposable test database.
   - Verify migrations, persistence across app restart, ownership isolation, duplicate idempotency keys, and deletion behavior.

**Checkpoint:** A test can create a conversation, restart the app, read it as its owner, and prove a different owner cannot read it.

#### D. Build the first text conversation route

Build bottom-up in this order: schemas → repository/provider boundary → service/workflow → unit tests → router → API tests. Do not put prompts or model calls in a FastAPI route.

1. [ ] Create `chat/schemas.py`.
   - Define `CreateConversationRequest`, `ConversationResponse`, `SendMessageRequest`, `MessageResponse`, `CitationResponse`, and `SafetyResponse`.
   - Bound message length and validate locale/context fields.
2. [ ] Create `chat/prompts.py`.
   - Define versioned system instructions for Marathi-first responses, source citations, uncertainty, and expert referral.
   - Keep prompts free of secrets and test that safety/evidence rules are represented.
3. [ ] Create `integrations/llm.py`.
   - Define a `ChatModelProvider` protocol with `generate(messages, *, temperature, max_tokens)` (or the selected streaming equivalent).
   - Implement `GroqChatModel` using the existing Groq/LangChain setup only after configuration is validated.
   - Replace import-time global model construction in the old `backend/src/backend/models/llms.py` as part of the migration; client creation must be lazy/configured and errors explicit.
   - Test the adapter with a fake provider; use provider contract tests only when credentials are available.
4. [ ] Create `workflows/state.py` and `workflows/chat_flow.py`.
   - Define `AssistantState` with request/conversation IDs, locale, user text, evidence, citations, safety flags, answer, and workflow version.
   - Add `build_chat_graph()` and small nodes for `validate_input`, `detect_intent_and_context`, `compose_answer`, `safety_review`, and `persist_and_respond`.
   - First use a fake model/evidence source so workflow behavior can be tested without paid API calls.
5. [ ] Create `chat/service.py`.
   - Add `ChatService.create_conversation()` and `ChatService.send_message()`.
   - Validate ownership, store the user turn, invoke the workflow, store the assistant result, and return a typed response.
   - Handle idempotency and provider failures without returning a fake success.
6. [ ] Create `chat/router.py`.
   - `POST /v1/conversations` → create a conversation.
   - `GET /v1/conversations/{conversation_id}` → get an owned conversation.
   - `GET /v1/conversations/{conversation_id}/messages` → list owned conversation messages.
   - `POST /v1/conversations/{conversation_id}/messages` → send a text turn; later add SSE only after non-streaming behavior works.
   - Routes validate HTTP input, call `ChatService`, and map domain errors; they contain no business logic.
7. [ ] Add chat unit tests, API tests, and fake-provider integration tests.
   - Verify normal exchange, empty/long text, missing conversation, cross-owner access, provider timeout, persistence, retry/idempotency, and abstention.

**Checkpoint:** A test client can create a conversation and exchange a message; no real user-facing agricultural claim is enabled yet.

#### E. Add approved-source RAG and citations

1. [ ] Create `knowledge/schemas.py` with `SourceMetadata`, `RetrievedChunk`, and `Citation`.
2. [ ] Create `knowledge/sources.py`.
   - Implement source metadata validation, approval/expiry status, and citation formatting.
3. [ ] Create `knowledge/repository.py`.
   - Define `KnowledgeRepository.search(query_embedding, filters, top_k)` and `upsert(chunks, corpus_version)`.
   - Implement `PineconeKnowledgeRepository` in `integrations/vector_store.py`, not in a route or prompt.
4. [ ] Create `integrations/embeddings.py`.
   - Define an `EmbeddingProvider` protocol and the selected provider adapter; validate dimensions and errors.
5. [ ] Create `knowledge/ingestion.py`.
   - Implement `parse_source()`, `chunk_source()`, `embed_chunks()`, and `publish_release()`.
   - Preserve source IDs, page/section, language, crop/region, review status, dates, and corpus version on every chunk.
6. [ ] Create `knowledge/service.py`.
   - Implement `retrieve_evidence(query, context)` with approved/current filters, relevance thresholds, and citation construction.
   - Return an explicit no-evidence outcome rather than an empty success.
7. [ ] Create `scripts/ingest_knowledge.py`.
   - Add a CLI entry point that validates a manifest, previews ingestion, and requires explicit approval/configuration before publishing.
8. [ ] Update `workflows/chat_flow.py`.
   - Add retrieval before answer generation and `evidence_check`/`safety_review` before persistence.
   - The model may summarize retrieved evidence but must not invent source records or citations.
9. [ ] Add a versioned, reviewed Marathi evaluation set in `backend/tests/` or a protected evaluation-data location; do not commit licensed/private source dumps.
10. [ ] Test approved/current filters, no results, stale sources, citations, relevance threshold, provider outage, and retrieved-text prompt injection.

**Checkpoint:** Each factual test answer has a matching approved citation, or the workflow asks a question/abstains. An agronomist approves the evaluation before live advice is enabled.

#### F. Build the browser chat against the API

1. [ ] Scaffold Vite + React + TypeScript under `frontend/`; add `frontend/README.md` with install/run/test commands.
2. [ ] Create `frontend/src/api/types.ts` with TypeScript versions of the public request/response schemas.
3. [ ] Create `frontend/src/api/client.ts`.
   - Implement typed functions `createConversation()`, `getConversationMessages()`, and `sendMessage()`.
   - Read only the backend base URL from frontend configuration; never put provider secrets in frontend variables.
4. [ ] Create `features/chat/ChatPage.tsx`, `MessageList.tsx`, `MessageComposer.tsx`, and `CitationList.tsx`.
   - Track loading/error/success states, disable duplicate submissions, show citations and abstention clearly, and provide retry.
5. [ ] Wire routes in `App.tsx` and entry point in `main.tsx`; configure local development CORS explicitly on the backend.
6. [ ] Add component tests for submit, loading, errors, citations, keyboard use, and mobile layouts; add one browser end-to-end text exchange.

**Checkpoint:** From a browser, a user can submit a test question to the local API and see the persisted response and citations.

#### G. Add image upload and classification

1. [ ] Create `vision/schemas.py` with `CreateUploadRequest`, `UploadAuthorizationResponse`, `AnalyzeImageRequest`, `ImageAnalysisResponse`, and prediction/uncertainty models.
2. [ ] Create `vision/repository.py` for owned `MediaAsset` and `ImageAnalysis` persistence; add their database tables and migration.
3. [ ] Create a private object-storage adapter (add `integrations/object_storage.py` when this phase begins).
   - Implement `create_presigned_upload()`, `verify_uploaded_object()`, `read_object()`, and `delete_object()`.
4. [ ] Create `vision/classifier.py`.
   - Define a `CropClassifier` interface and versioned model loader/predictor returning classes, scores, quality/OOD results, and model version.
5. [ ] Create `vision/service.py`.
   - Implement `authorize_upload()`, `validate_image()`, `analyze_image()`, and `delete_media()`.
   - Verify object ownership, byte limits, actual file type, safe decoding, EXIF removal, and uncertainty thresholds.
6. [ ] Create `vision/router.py`.
   - `POST /v1/media/uploads` → authorize one upload.
   - `POST /v1/images/analyze` → queue/perform analysis for an owned media ID.
   - `GET /v1/images/{analysis_id}/result` → return the owned result.
   - `DELETE /v1/media/{media_id}` → delete media and related references.
7. [ ] Add worker entry point under `backend/src/sasyapala/vision/worker.py` only when inference needs to run asynchronously; verify ownership again in the worker.
8. [ ] Add `ml/vision/README.md`, `configs/`, and `src/dataset.py`, `train.py`, `evaluate.py`, and `predict.py`.
   - Document licensed data acquisition; never commit private/raw field images.
9. [ ] Create `frontend/src/features/images/ImageUpload.tsx` and `ImageResult.tsx`; show possible-match wording, citations, retake, and escalation.
10. [ ] Test invalid files, large files, EXIF stripping, upload ownership, low quality, OOD, unsupported classes, worker failure, and deletion.

**Checkpoint:** Upload → validation → classifier → uncertain or possible-match result works end-to-end, and no UI labels a prediction as a confirmed diagnosis.

#### H. Add realtime voice

1. [ ] Create `voice/protocol.py`.
   - Define validated client/server events: `session.start`, `session.ready`, audio frame, `turn.end`, `interrupt`, transcript partial/final, assistant text/audio chunk, citation, done, and error.
2. [ ] Create `integrations/speech.py` and `voice/providers.py`.
   - Define `StreamingASR` and `StreamingTTS` protocols, then implement the selected provider adapters.
3. [ ] Create `voice/service.py`.
   - Implement session lifecycle, consent/ownership checks, bounded audio buffering, turn coordination, cancellation, and cleanup.
   - Send only finalized transcripts to the existing `ChatService`/workflow; partial transcripts never trigger advice or tools.
4. [ ] Create `voice/router.py`.
   - Implement `WS /v1/voice/sessions/{session_id}` with authentication, message size limits, heartbeat/idle timeout, protocol validation, backpressure, and documented close codes.
5. [ ] Create `frontend/src/features/voice/VoiceControls.tsx` and `Transcript.tsx`.
   - Request microphone permission only after a user action; show consent, recording state, transcript, interruption, and text fallback.
6. [ ] Add protocol/service tests and browser/device tests for permissions, disconnect, cancel, reconnect, out-of-order frames, provider outage, and raw-audio non-retention.

**Checkpoint:** Voice conversations reuse the safe text-answer path; interruption works; a transcript/text alternative is always available.

#### I. Add deletion, citations, and user data controls

1. [ ] Create `knowledge/router.py` and add `GET /v1/sources/{source_id}`; implement `KnowledgeService.get_public_source()` to return only public, approved citation metadata.
2. [ ] Create `api/data.py` and add `DELETE /v1/me/data`; implement `DeletionService.start_deletion()`.
3. [ ] Create `database` records and worker handling for `DeletionJob`; delete owned rows, media objects, caches/queues, and eligible trace references according to policy.
4. [ ] Add confirmation/status UX and a documented backup-expiry limitation.
5. [ ] Test authorization, idempotent deletion requests, partial failure/retry, and audit redaction.

**Checkpoint:** A user can request deletion and the service records progress without exposing or deleting another user's data.

#### J. Deploy, operate, and release

1. [ ] Add `backend/Dockerfile`, root `.dockerignore`, and a local compose file only for services used locally (for example PostgreSQL and Redis).
2. [ ] Add CI workflow under `.github/workflows/` for lint, type checks, tests, migration checks, secret/dependency scans, and build.
3. [ ] Add `docs/runbooks/deploy.md`, `rollback.md`, `backup-restore.md`, and `incident-response.md`.
4. [ ] Add environment-specific deployment configuration without secrets; configure production secrets in the hosting provider's secret manager.
5. [ ] Add metrics/tracing initialization and dashboards; verify redaction before enabling external tracing.
6. [ ] Run staging migration, smoke/e2e, load, security, deletion, backup-restore, and outage exercises before a supervised pilot.
7. [ ] Record model, workflow, corpus, and API versions in each release; test rollback to the previous compatible versions.

**Checkpoint:** A clean CI run builds the service; staging deployment, health checks, alerts, restore, and rollback all work before pilot users are invited.

### Final API surface, in implementation order

| Order | Method/path | Implemented by | Purpose |
|---|---|---|---|
| 1 | `GET /health/live` | `api/health.py` | Process liveness |
| 2 | `GET /health/ready` | `api/health.py` | Dependency readiness |
| 3 | `POST /v1/conversations` | `chat/router.py` | Create an owned conversation |
| 4 | `GET /v1/conversations/{conversation_id}` | `chat/router.py` | Read an owned conversation |
| 5 | `GET /v1/conversations/{conversation_id}/messages` | `chat/router.py` | Load conversation history |
| 6 | `POST /v1/conversations/{conversation_id}/messages` | `chat/router.py` | Send a text turn; add SSE after normal requests work |
| 7 | `GET /v1/sources/{source_id}` | `knowledge/router.py` | Read public citation metadata |
| 8 | `POST /v1/media/uploads` | `vision/router.py` | Authorize a constrained upload |
| 9 | `POST /v1/images/analyze` | `vision/router.py` | Start image analysis |
| 10 | `GET /v1/images/{analysis_id}/result` | `vision/router.py` | Read an owned analysis result |
| 11 | `WS /v1/voice/sessions/{session_id}` | `voice/router.py` | Realtime voice events/audio |
| 12 | `DELETE /v1/me/data` | `api/data.py` | Start user-data deletion |

For **every** endpoint, follow the same order: define the request/response schema → implement service behavior → implement persistence/provider boundary → test service behavior → add the thin route → test HTTP status/body/auth → document it in OpenAPI → connect the frontend. This is the intended “class/function/file/folder, then API” sequence.

## Cross-phase definition of done

- [ ] User-visible behavior matches the documented API and consent contract.
- [ ] Tests cover the introduced behavior and relevant failure/uncertainty paths.
- [ ] No secrets or unnecessary personal/media data are exposed in source, logs, traces, or client bundles.
- [ ] Agricultural claims have approved evidence or an explicit clarification, abstention, or escalation outcome.
- [ ] User data is ownership-checked, retained only as approved, and deletable under the documented policy.
- [ ] Operational changes include health signals, failure behavior, and updated runbooks/docs.
- [ ] Release artifacts identify the deployed code, model, workflow, and knowledge-corpus versions.
