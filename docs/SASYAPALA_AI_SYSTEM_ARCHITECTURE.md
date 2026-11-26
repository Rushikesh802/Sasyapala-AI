# SASYAPĀLA AI — Complete System Architecture Plan

**Status:** MVP architecture proposal  
**Last updated:** 26 November 2026  
**Primary users:** Farmers and agricultural field workers in India  
**MVP language:** Marathi (`mr`)  
**MVP modalities:** Text, crop-image classification, and real-time conversational voice

---

## 1. Executive summary

SASYAPĀLA AI is a Marathi-first agricultural assistance system for practical crop, pest, disease, weather, and farm-management questions. The MVP combines grounded text assistance, crop image classification, and low-latency streaming voice. It uses **FastAPI** at the API boundary; **LangGraph** for explicit workflows; **LangChain** integrations for models, retrievers, and tools; **Pinecone** for agricultural knowledge retrieval; **LangSmith** for tracing and evaluation; and **MCP** for controlled external data/tool connections.

The system is advisory. Image classification predicts a supported class; it does not provide lesion maps, severity estimates, laboratory diagnosis, or guaranteed treatment. Communicate uncertainty, cite sources, and route high-impact or ambiguous cases to a local agricultural expert/KVK/extension service. Chemical advice requires a locally applicable, vetted source and safety/label context.

## 2. Scope, goals, and assumptions

### MVP goals
- Answer common Indian agriculture questions in clear Marathi with source-grounded responses.
- Accept crop/leaf images and classify among supported crop-health labels.
- Support conversational voice with streaming speech input and output, interruption/cancel, and transcript display.
- Extend to Hindi, English, and other Indian languages without changing domain workflows.
- Keep user, farm, conversation, consent, and media records under application control.

### MVP boundaries
- Pilot crop list and districts must be chosen with local agronomists. Start with a small, explicitly documented Maharashtra pilot taxonomy; do not imply statewide coverage before validation.
- Vision is **classification only** (supported healthy/disease classes plus `unknown/other`). No detection, lesion localization, segmentation, severity score, or multi-disease diagnosis in MVP.
- Marathi is the supported default. Other languages are future extensions after language-specific QA.
- Voice is real-time/streaming at transport and speech layers. Agricultural reasoning may take longer; stream progress and safe answer chunks when available.
- RAG uses curated, versioned content. Live weather/market facts require an enabled provider and freshness metadata; never fabricate unavailable current data.

### Assumptions and open decisions
Android/mobile web, intermittent rural connectivity and low-end devices are expected. Rights to images, agronomic content and provider services will be secured. Select pilot districts/crops; approved guidance sources; LLM, embedding, speech and translation providers; hosting region; retention; consent UX; target latency/budget; escalation directory; and account model. Recheck provider availability, Marathi quality, price, SLA, data location and terms before launch. Adapters allow provider replacement.

## 3. Architecture principles
1. Ground answers in reviewed local guidance; cite source and date; abstain when evidence is weak.
2. Separate visual prediction from agricultural advice.
3. Marathi-first UX, language-neutral core: store canonical crop/disease IDs and structured facts.
4. Use explicit graph workflows; tool permissions are enforced in code.
5. Start as a modular monolith plus independently scalable voice/vision workers.
6. Minimize personal data and make retention/deletion explicit.

## 4. Architecture overview

```mermaid
flowchart LR
  F[Farmer app] -->|HTTPS| API[FastAPI]
  F <-->|WebSocket audio/events| VG[Realtime voice gateway]
  API --> AUTH[Auth, consent, quotas]
  API --> CHAT[Conversation service]
  API --> IMG[Image intake]
  VG --> ASR[Streaming ASR adapter]
  ASR --> CHAT
  CHAT --> LG[LangGraph]
  LG --> RET[RAG retriever]
  RET --> PC[(Pinecone)]
  LG --> MCP[MCP client gateway]
  MCP --> EXT[Weather / market / agri sources]
  LG --> LLM[LLM provider adapter]
  LG --> SAFE[Safety and evidence checks]
  SAFE --> TTS[Streaming TTS adapter]
  TTS --> VG
  API --> PG[(PostgreSQL)]
  CHAT --> RD[(Redis)]
  IMG --> S3[(Private object storage)]
  IMG --> CV[Classifier service]
  LG -. redacted traces .-> LS[LangSmith]
  ING[Curated content pipeline] --> PC
  ING --> PG
```

```mermaid
flowchart TB
  CDN[CDN / WAF / TLS] --> IN[Ingress]
  IN --> FA[FastAPI replicas]
  IN --> VG[Voice gateway replicas]
  FA --> PG[(PostgreSQL)]
  FA --> RD[(Redis)]
  FA --> S3[(Private object storage)]
  FA --> PN[(Pinecone)]
  WK[Async workers] --> PN
  WK --> CV[CPU/GPU inference pool]
  FA --> EXT[LLM / MCP / speech provider adapters]
  FA -. redacted .-> LS[LangSmith]
```

## 5. Service boundaries

| Module | Responsibilities | Boundary |
|---|---|---|
| FastAPI gateway | Auth, validation, quotas, request IDs, REST, upload authorization | No vendor credentials in clients; no prompts in routes |
| Conversation service | Message persistence, ownership, graph invocation, stream events | Cannot bypass graph policies |
| LangGraph | Intent routing, retrieval/tool selection, safety, answer composition | No arbitrary DB, shell, or network access |
| RAG module | Ingestion, chunking, embeddings, Pinecone upsert/query, provenance | PostgreSQL remains source registry of record |
| Vision module | Image validation, preprocessing, versioned inference, calibration, abstention | No treatment prescription or localization |
| Voice gateway | WebSocket, audio streaming, VAD/turns, ASR/TTS, interruption/backpressure | No raw audio retention by default |
| MCP gateway | Allowlisted servers, auth, schema validation, timeouts, normalization | No unrestricted model tool execution |
| Content/admin pipeline | Curator review, source licensing, ingestion, releases | Unreviewed content cannot become advice |
| Observability | Metrics, redacted logs/traces, quality dashboards | No raw media, phone numbers or unnecessary PII |

Initially deploy API/conversation/graph as a modular monolith; scale voice and vision separately when their resource profiles require it.

## 6. End-to-end workflows

### Text question
1. Client submits Marathi text, optional conversation ID, locale and idempotency key.
2. FastAPI checks identity/consent, size, language, quota and ownership; writes user turn to PostgreSQL.
3. Graph detects intent/context and sensitive-topic flags.
4. Retriever queries Pinecone using language, crop/region and active corpus filters.
5. If fresh external data is required, policy may call an approved read-only MCP tool with bounded arguments and timeout.
6. Compose Marathi answer with citations; safety/evidence checks decide respond, clarify, abstain or escalate.
7. Persist response and minimal version/audit data; stream events; send redacted trace to LangSmith.

### Image classification
1. Client requests upload authorization; API returns short-lived single-object presigned URL and media ID.
2. Client uploads to private object storage and submits media ID with crop/region context.
3. Worker verifies ownership, bytes/type/size/checksum, safely decodes, strips EXIF, normalizes orientation/resolution, checks quality.
4. Classifier returns ranked class probabilities, model version and quality/OOD signals. It emits no lesion coordinates.
5. Low quality, unsupported crop, low confidence/margin or OOD returns `uncertain`; ask for a better photo or expert confirmation.
6. For supported confident classes, retrieve approved guidance and explain as a possible match with citations. Chemical recommendations require vetted applicable guidance.
7. Store inference metadata/media reference. Raw image retention follows consent policy; deletion removes object and references.

### Realtime voice

```mermaid
sequenceDiagram
  participant App as Farmer app
  participant VG as Voice gateway
  participant ASR as Streaming ASR
  participant G as LangGraph
  participant R as RAG / MCP
  participant TTS as Streaming TTS
  App->>VG: Start session (mr-IN, consent)
  App->>VG: Audio frames
  VG->>ASR: Stream audio
  ASR-->>VG: Partial/final Marathi transcript
  VG-->>App: Transcript/listening events
  VG->>G: Final utterance + context
  G->>R: Retrieve evidence / allowed live tool
  R-->>G: Sources + timestamps
  G-->>VG: Safe answer chunks
  VG->>TTS: Marathi text chunks
  TTS-->>VG: Audio chunks
  VG-->>App: Audio + transcript + citations + done
  App->>VG: Interrupt/cancel (optional)
```

Use bounded buffers, sequence numbers, heartbeat, idle timeout and cancellation propagation. Partial transcripts do not trigger tools. Start TTS on complete safe sentence/chunks; cancel output immediately on interruption or invalidation. Persist transcripts only per consent/retention policy; raw audio is ephemeral by default.

## 7. LangGraph state and nodes

Conceptual state (never place media bytes, secrets, signed URLs or full PII in it):

```python
class FarmAssistantState(TypedDict, total=False):
    request_id: str
    user_id: str
    conversation_id: str
    modality: Literal["text", "image", "voice"]
    input_text: str
    transcript: str
    locale: str                 # MVP mr
    crop_id: str | None         # canonical ID
    region_id: str | None
    image_id: str | None
    vision_result: dict         # version, classes, confidence, abstain reason
    intent: str
    evidence: list[dict]        # source IDs, spans, timestamps, scores
    tool_results: list[dict]
    safety_flags: list[str]
    answer_text: str
    citations: list[dict]
    needs_clarification: bool
    escalation: dict | None
    workflow_version: str
```

Graph: `validate_input` → `detect_intent_and_context` → branch to `text_qa`, `image_qa`, or `voice_qa` (voice transport remains outside graph). Text uses `retrieve_evidence` → optional `select_live_tool` → `call_allowlisted_mcp_tool` → compose. Image uses `load_vision_result` → `retrieve_label_guidance` → compose. Every path passes `safety_review` and `evidence_check`, then `persist_and_respond`, `ask_clarifying_question`, or `escalate/abstain`. Side effects require explicit confirmation; MVP tools are read-only. Checkpoint only when resumability is needed, with TTL and user-bound thread IDs.

LangGraph provides stateful workflows and streaming/persistence patterns; keep audio transport outside the graph ([overview](https://docs.langchain.com/oss/python/langgraph/overview), [streaming](https://docs.langchain.com/oss/python/langgraph/streaming), [persistence](https://docs.langchain.com/oss/python/langgraph/persistence)).

## 8. RAG ingestion and retrieval

### Sources and ingestion
Prioritize ICAR, state agricultural universities, Maharashtra Agriculture Department, KVKs and other rights-cleared expert sources. Register owner, date, district/crop applicability, language, license, reviewer, effective/expiry dates. Live weather/market feeds are tools, not static corpus truth.

Pipeline: curator approval → parse/normalize PDF/HTML/FAQ while preserving warnings, units, dates and tables → semantic section chunks with stable source spans → multilingual embeddings tested on Marathi agricultural queries → Pinecone upsert with metadata (`language`, `crop_ids`, `region_ids`, `topic`, `source_id`, `source_date`, `expires_at`, `review_status`, `corpus_version`) → retrieval regression and expert review → promote/rollback corpus version.

### Retrieval policy
Normalize query/context; apply filters for approved/current content, language, crop and region; retrieve top-k and optionally rerank/hybrid search. Enforce relevance/evidence thresholds. Return citation title, agency, date, section/page and URL. If evidence is absent, clarify or abstain. Pinecone stores vectors/metadata; PostgreSQL owns source registry and lifecycle. See [indexing overview](https://docs.pinecone.io/guides/index-data/indexing-overview) and [metadata filtering](https://docs.pinecone.io/guides/search/filter-by-metadata).

## 9. Vision training, inference, uncertainty

### Training
Define an agronomist-approved per-crop taxonomy: healthy, supported diseases/pests, `other_or_unknown`. Collect licensed field images across districts, cultivars, growth stages, devices, lighting and backgrounds, including hard negatives/non-leaf images. Track consent/source/labels. Use reviewer agreement and adjudication. Split by farm/source/location/capture session to avoid leakage; reserve district/device holdouts. Start with transfer learning on a compact classifier and compare latency, calibration, imbalance and robustness. Version dataset/model/config and evaluation report.

Measure per-class precision/recall/F1, macro-F1, calibration/ECE, confusion matrix, OOD rejection, subgroup performance and latency. Thresholds are chosen with agronomists from pilot evidence, not invented here.

### Runtime
Validate type by bytes, decode under resource limits, normalize EXIF/orientation and size, reject corrupt images. Use calibrated class-specific confidence/margin thresholds plus image quality/OOD checks. Unsupported crop, poor quality, low confidence, low margin or OOD → `uncertain`, retake/context request or expert referral. Show “possible match,” not diagnosis. Feedback enters a review queue only with consent; farmer uploads are never silently used for training.

PyTorch's official [transfer learning tutorial](https://docs.pytorch.org/tutorials/beginner/transfer_learning_tutorial.html) is a baseline, not evidence of local accuracy.

## 10. Marathi speech, translation and TTS

MVP locale is `mr-IN` for UX; normalize provider codes as needed. Respect user-selected language; language detection only suggests. Keep crop/disease IDs, units and dates canonical. Maintain reviewed Marathi glossary; never translate chemical names/doses ad hoc; preserve numeric units and safety warnings.

Create `StreamingASR`, `TextTranslator`, `StreamingTTS` adapters. Evaluate BHASHINI and alternatives for Marathi model availability, real streaming, latency, terms, authentication and data handling ([BHASHINI portal](https://bhashini-developer-portal.bhashini.co.in/docs/get-started), [ASR](https://bhashini-developer-portal.bhashini.co.in/docs/developer-guide/asr/quickstart), [TTS](https://bhashini-developer-portal.bhashini.co.in/docs/developer-guide/tts/quickstart)). Prefer Marathi ASR → Marathi reasoning → Marathi TTS if quality passes. Translation fallback retains original transcript, translated text, language and confidence. Evaluate ASR WER/code-switching/noise, terminology translation, TTS intelligibility, and end-to-end latency with Marathi field users. Support VAD/end-turn, echo handling, interruption, reconnect, and text fallback.

## 11. MCP integration

MCP is a protocol, not a trust boundary. Host a client/gateway for explicitly configured servers. Example read-only tools: `get_weather_forecast(location_id,date_range)`, `get_market_prices(mandi_id,commodity_id,date)`, `get_agri_advisory(crop_id,region_id,topic)`, `lookup_extension_contact(district_id)`.

Each has strict JSON schema, server-side auth, allowlist, timeout, response cap, rate limit, and normalized provenance (`provider`, `source_url`, `fetched_at`, `valid_until`). Validate units/dates/IDs; tool output is untrusted evidence. Model may request a tool; policy code decides. Reject arbitrary URLs, paths, SQL, shell, and user-defined server connections. Keep write actions out of MVP. Remote MCP uses authenticated TLS and least privilege; audit redacted arguments/outcomes. Test prompt injection in tool descriptions/results. References: [MCP architecture](https://modelcontextprotocol.io/docs/learn/architecture), [server tools](https://modelcontextprotocol.io/docs/learn/server-concepts), [security best practices](https://modelcontextprotocol.io/docs/tutorials/security/security_best_practices).

## 12. API endpoints and payloads

All endpoints use `/v1`, bearer auth, request IDs, idempotency for mutations, ownership checks and consistent errors.

| Method/path | Purpose |
|---|---|
| `POST /v1/conversations` | Create conversation, locale and consent |
| `POST /v1/conversations/{id}/messages` | Text turn; optionally SSE |
| `POST /v1/media/uploads` | Constrained upload authorization |
| `POST /v1/images/analyze` | Analyze uploaded image |
| `GET /v1/images/{id}/result` | Fetch owned analysis |
| `WS /v1/voice/sessions/{id}` | Realtime audio/events |
| `GET /v1/sources/{id}` | Citation metadata/public URL |
| `DELETE /v1/me/data` | Start data deletion |
| `GET /health/live`, `/health/ready` | Liveness/readiness |

Text request:
```json
{
  "message": "माझ्या सोयाबीनच्या पानांवर डाग आहेत. काय करावे?",
  "locale": "mr-IN",
  "context": {"crop_id": "soybean", "district_id": "pune"},
  "stream": true,
  "idempotency_key": "client-generated-uuid"
}
```
Response:
```json
{
  "conversation_id": "conv_123", "message_id": "msg_456", "status": "completed",
  "answer": "फोटो/लक्षणांवरून ...",
  "citations": [{"source_id":"src_8","title":"विभागीय मार्गदर्शक","date":"2025-06-01","section":"पानावरील लक्षणे","url":"https://example.gov.in/advisory"}],
  "safety": {"confidence":"moderate","needs_expert_confirmation":true},
  "workflow_version": "agri-assistant-1"
}
```

Upload request/response:
```json
{"purpose":"crop_image","content_type":"image/jpeg","size_bytes":1834000,"sha256":"..."}
```
```json
{"media_id":"med_123","upload_url":"https://storage.example/...","expires_at":"2026-11-26T16:00:00Z","required_headers":{"Content-Type":"image/jpeg"}}
```
Image analysis:
```json
{"media_id":"med_123","crop_id":"tomato","locale":"mr-IN","context":{"district_id":"nashik","growth_stage":"flowering"}}
```
```json
{"analysis_id":"img_789","status":"uncertain","model_version":"crop-cls-0.4.2","prediction":null,"message":"फोटो स्पष्ट दिसत नाही. कृपया पानाचा जवळून, उजेडात फोटो घ्या.","next_step":"retake_image","citations":[]}
```

Voice starts with `session.start` `{ "locale":"mr-IN", "audio_format":"pcm_s16le", "sample_rate_hz":16000 }`, followed by binary audio frames and `turn.end`/`interrupt`. Server events: `session.ready`, `transcript.partial/final`, `assistant.text.delta`, `assistant.audio.chunk`, `citation`, `assistant.done`, `error`. Bound frame size/duration, sequence events, document close codes; never expose provider credentials.

Errors: `{"error":{"code":"IMAGE_UNSUPPORTED","message":"हा फोटो प्रकार समर्थित नाही.","request_id":"req_123","retryable":false}}`. Use 401/403 auth/ownership, 413 size, 422 invalid input, 429 quota, 503 dependencies.

## 13. Data stores

### PostgreSQL
Source of truth for `users`, `consents`, optional `farms`, `conversations`, `messages`, `media_assets`, `image_analyses`, `citations`, `knowledge_sources/documents`, `corpus_releases`, `model_releases`, `tool_audit_events`, `deletion_jobs`, `feedback`. Enforce ownership with repository checks and row-level security/equivalent; migrations, encrypted backups, least-privilege roles. See [PostgreSQL row security](https://www.postgresql.org/docs/current/ddl-rowsecurity.html).

### Redis
Short-lived session coordination, WebSocket state, rate limits, event fan-out and bounded queues. Streams/consumer groups may support replayable asynchronous events; define trimming, persistence and failover consciously; Redis must not be sole durable conversation store. Use TTL; avoid raw media/long-lived PII. [Redis Streams docs](https://redis.io/docs/latest/develop/data-types/streams/).

### Object storage and Pinecone
Private S3-compatible buckets for media and source documents; encryption, blocked public access, random keys, MIME/size constraints, lifecycle deletion and short-lived presigned URLs. Presigned URLs are bearer secrets ([AWS S3 docs](https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html)). Pinecone stores vectors/search metadata, not authoritative user records or sole document copies. Separate environments and version corpus releases.

## 14. Security, privacy, and safety

TLS, encrypted stores/backups, managed secrets, least privilege. Check ownership on every operation; quotas, throttling, size limits. Validate uploads by signature, scan where available, decode in isolated workers, strip EXIF/geolocation. Obtain clear media/voice retention and model-improvement consent; raw audio ephemeral by default. Deletion must cover object storage, PostgreSQL, caches, queues and eligible logs, with documented backup limits. Redact names, phone numbers, coordinates, signed URLs and raw content from traces. Configure vendor retention/training contractually. Treat retrieved documents and MCP results as untrusted. Provide uncertainty language; no guaranteed diagnosis/yield. Expert confirmation for severe disease, pesticide use and high-stakes advice. Security review, dependency scanning, secret rotation, restore drills and incident plan before pilot.

## 15. LangSmith observability and evaluation

Trace graph/model/retrieval/vision handoff/MCP/safety and streaming milestones with workflow/version tags. Capture latency, token/provider usage, retrieval IDs/scores, versions and outcomes. Redact before LangSmith; disable raw audio/image capture; sample routine traces and retain full synthetic/evaluation traces.

Marathi agronomist-reviewed datasets measure Q&A correctness, citation relevance/freshness, unsupported claims, safety, dialect/code-switching; image per-class and abstention quality; ASR WER, turn completion, interruption recovery, first-audio latency/TTS clarity; MCP freshness/schema/timeouts/injection resistance. Gate releases on offline regressions, then canary. See [LangSmith tracing](https://docs.smith.langchain.com/observability) and [evaluation](https://docs.smith.langchain.com/evaluation).

## 16. Deployment and operations

Containerize API, voice, workers and classifier with pinned dependencies/non-root runtime. Start with managed PostgreSQL, Redis, object storage, Pinecone. Separate local/dev/staging/prod credentials, indexes and buckets; infrastructure as code, immutable images, migration/release manifests. CI includes formatting/types, unit/integration/contract/security, dependency/container scanning, migrations and model-evaluation gates. Stage → smoke → canary/rolling deploy with rollback.

Autoscale API on concurrency/CPU, voice on sessions/network pressure, workers on queue age, inference on queue/GPU. Use bounded provider concurrency, timeouts and circuit breakers. Liveness checks process only; readiness checks dependencies. Degrade to text if speech fails, RAG-only if live tools fail, unknown/retake if classifier fails. Back up PostgreSQL and source registry; test restore. Alert on error rate, p95, queue age, provider spend, empty retrieval, abstention and safety events.

## 17. Testing and release gates

- Unit: validation, locale, policy routing, thresholds, citation, redaction, idempotency.
- Integration: PostgreSQL ownership, Redis TTL, object lifecycle, Pinecone filtering, provider/MCP schemas and timeouts.
- E2E: text/image/voice/interruption/disconnect/deletion/provider outages/unsupported language.
- ML/data: leakage audit, label agreement, class metrics, calibration, OOD, quality edge cases, district/device holdouts.
- Security: tenant isolation, upload abuse, prompt injection/poisoning, tool bypass, log leaks, quotas.
- Human evaluation: Marathi fluency, agricultural correctness, dialect comprehension, low-literacy voice usability, safe chemical language.
- Pilot gate: agronomist signoff, privacy/security review, rollback tested, limitations visible, thresholds based on local evidence.

## 18. Failure handling

| Failure | Response |
|---|---|
| Pinecone timeout/empty | Bounded retry; clarify or state inability to verify; no invented citation |
| LLM timeout/quota | Retry once with jitter if safe; brief Marathi retry response |
| MCP stale/unavailable | Mark live data unavailable/stale; use approved static source or retry |
| ASR/TTS disconnect | Transcript/text fallback, reconnect/repeat; cancel on interruption |
| Low-quality/unknown image | Request clearer photo/crop context; no assertion |
| PostgreSQL unavailable | Fail closed for auth/user data; no cross-user cached response |
| Redis unavailable | REST text may continue; degrade realtime session; durable data stays in PostgreSQL |
| Upload failure | Expire session, retry, clean incomplete object; never analyze unverified object |
| Cost/quota cap | Rate-limit or approved fallback; hide provider internals |

Use timeouts, bounded retries, circuit breakers, idempotency and dead-letter handling. Do not automatically retry non-idempotent actions.

## 19. Scaling and cost

Drivers: LLM tokens, speech minutes, image inference/GPU, embeddings, Pinecone, managed data and observability. Track cost per conversation/voice minute. Control with small intent models, retrieval before generation, short context, non-personal versioned FAQ cache, batched offline embeddings, image resizing, validated quantization, concurrency limits, voice idle timeouts, trace sampling and retention. Never cache weather/market beyond freshness. Budget alarms/quotas before rollout. Scale API statelessly, workers by queue depth, inference pools by load; tune Pinecone/PostgreSQL from measured recall/latency. SLO/traffic targets remain open until pilot.

## 20. Repository structure

```text
sasyapala-ai/
├── apps/{api,voice-gateway,worker,vision-service}/
├── packages/{domain,graph,rag,mcp_gateway,providers,persistence,observability}/
├── ml/{vision,evaluation}/
├── knowledge/       # manifests only; no unlicensed dumps
├── migrations/
├── infra/
├── tests/{unit,integration,e2e,security}/
├── docs/             # ADRs, data cards, runbooks
└── pyproject.toml
```

## 21. Phased roadmap

**Phase 0 — Discovery:** select districts/crops, partners, glossary, content rights, taxonomy, consent, providers and evaluation baselines; create data card/risk review.

**Phase 1 — Text RAG:** FastAPI auth/conversations, PostgreSQL, curated Marathi corpus, Pinecone retrieval, LangGraph workflow, citations, redacted LangSmith traces and expert evaluation.

**Phase 2 — Images:** field dataset, classifier, calibrated abstention, isolated inference, private upload and explanations. Pilot supported classes only.

**Phase 3 — Voice:** streaming ASR/TTS adapter, WebSocket events, interruptions, transcript fallback, consent, latency/dialect QA; opt-in cohort.

**Phase 4 — Field pilot:** supervised evaluation of task success, correctness, image performance, voice, connectivity, latency and cost; remediate before expansion.

**Future, outside MVP:** Hindi/English then other languages; broaden classes; evaluated detection/localization/segmentation/severity; offline mode; weather/market/scheme tools; expert handoff and optional field data capture. Each requires its own data and safety gate.

## 22. Risks and mitigation

| Risk | Mitigation |
|---|---|
| Sparse/biased images | Narrow taxonomy, holdouts, abstain, reviewed data expansion |
| Marathi dialect/code-switch errors | Field recordings with consent, transcript correction, text fallback, provider comparison |
| Stale/incorrect guidance | Curated registry, dates, citations, expert review, expiry and abstention |
| Overconfident vision | Calibration, class thresholds, OOD/quality checks, possible-match wording, escalation |
| MCP/RAG injection | Allowlist, schemas, read-only tools, untrusted outputs, security tests |
| Provider outage/lock-in | Adapters, circuit breakers, fallback and exit plan |
| Privacy leakage | Ephemeral audio, EXIF strip, short URLs, trace redaction, deletion workflow |
| Cost overrun | Per-user quotas, dashboards, bounded context/audio and budget caps |
| Rural connectivity | Text fallback, compact media, retry and safe resumability |
| Translation changes safety meaning | Glossary, entity/unit preservation, source-approved Marathi and bilingual review |

## 23. Open decisions

1. Pilot districts, crops/classes and extension escalation partners.
2. Content sources, licensing, update owner and freshness policy.
3. LLM, embedding, vision, ASR, translation/TTS models after local benchmarking.
4. Hosting region, residency, retention, consent and account model.
5. Volume, latency/availability SLOs, budget and support staffing.
6. Whether weather, mandi prices and government schemes enter MVP; approved providers.
7. Expert handoff threshold and workflow.
8. Whether feedback/media may be retained for model improvement and consent/review process.

## 24. Official technical references

- [FastAPI](https://fastapi.tiangolo.com/)
- [LangGraph overview](https://docs.langchain.com/oss/python/langgraph/overview), [streaming](https://docs.langchain.com/oss/python/langgraph/streaming), [persistence](https://docs.langchain.com/oss/python/langgraph/persistence)
- [LangChain](https://docs.langchain.com/oss/python/langchain/overview)
- [Pinecone indexing](https://docs.pinecone.io/guides/index-data/indexing-overview), [metadata filters](https://docs.pinecone.io/guides/search/filter-by-metadata)
- [LangSmith observability](https://docs.smith.langchain.com/observability), [evaluation](https://docs.smith.langchain.com/evaluation)
- [MCP architecture](https://modelcontextprotocol.io/docs/learn/architecture), [tools](https://modelcontextprotocol.io/docs/learn/server-concepts), [security](https://modelcontextprotocol.io/docs/tutorials/security/security_best_practices)
- [BHASHINI portal](https://bhashini-developer-portal.bhashini.co.in/docs/get-started), [ASR](https://bhashini-developer-portal.bhashini.co.in/docs/developer-guide/asr/quickstart), [TTS](https://bhashini-developer-portal.bhashini.co.in/docs/developer-guide/tts/quickstart)
- [PyTorch transfer learning](https://docs.pytorch.org/tutorials/beginner/transfer_learning_tutorial.html)
- [PostgreSQL row security](https://www.postgresql.org/docs/current/ddl-rowsecurity.html)
- [Redis Streams](https://redis.io/docs/latest/develop/data-types/streams/)
- [S3 presigned URLs](https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html)

---

**Decision summary:** Marathi-first; disease image classification only; real-time voice with streaming input/output; FastAPI + Pinecone + LangGraph + LangChain + LangSmith + MCP; PostgreSQL + Redis + private object storage. Abstain when evidence, image quality, confidence or supported coverage is insufficient.
