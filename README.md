
## Project tree

```text
sasyapala-ai/
├── backend/
│   ├── pyproject.toml              # Python project and dependencies
│   ├── .env.example                # names of settings; never real secrets
│   ├── alembic.ini                 # database migrations (add with PostgreSQL)
│   ├── migrations/                 # Alembic migration versions
│   ├── src/
│   │   └── sasyapala/
│   │       ├── __init__.py
│   │       ├── main.py             # create FastAPI app, include routers
│   │       ├── core/
│   │       │   ├── config.py       # settings/environment variables
│   │       │   ├── logging.py      # logging and sensitive-data redaction
│   │       │   ├── errors.py       # shared API/domain errors
│   │       │   └── security.py     # auth helpers (when user accounts exist)
│   │       ├── api/
│   │       │   ├── router.py       # combines feature routers under /v1
│   │       │   ├── dependencies.py # shared API dependencies
│   │       │   └── health.py       # readiness/liveness endpoints
│   │       ├── shared/
│   │       │   ├── ids.py          # common ID types/helpers
│   │       │   └── models.py       # truly shared small data types only
│   │       ├── chat/
│   │       │   ├── router.py       # HTTP endpoints for chat
│   │       │   ├── schemas.py      # request/response models
│   │       │   ├── service.py      # handles one chat turn
│   │       │   ├── prompts.py      # assistant instructions
│   │       │   └── repository.py   # conversation/message storage boundary
│   │       ├── knowledge/
│   │       │   ├── service.py      # retrieve relevant agriculture evidence
│   │       │   ├── sources.py      # source metadata and citations
│   │       │   ├── ingestion.py    # load/chunk/embed approved materials
│   │       │   └── repository.py   # vector search boundary (Pinecone later)
│   │       ├── workflows/
│   │       │   ├── chat_flow.py    # simple workflow first; LangGraph later
│   │       │   └── state.py        # small graph/workflow state
│   │       ├── vision/
│   │       │   ├── router.py       # image API endpoints
│   │       │   ├── schemas.py      # image request/result models
│   │       │   ├── service.py      # validate image and call classifier
│   │       │   ├── classifier.py   # model loading and prediction interface
│   │       │   └── repository.py   # analysis/media metadata storage
│   │       ├── voice/
│   │       │   ├── router.py       # WebSocket session endpoint (later)
│   │       │   ├── protocol.py     # client/server event types
│   │       │   ├── service.py      # voice turn/session coordination
│   │       │   └── providers.py    # ASR/TTS adapter interfaces
│   │       ├── integrations/
│   │       │   ├── llm.py          # LLM provider adapter
│   │       │   ├── embeddings.py   # embedding provider adapter
│   │       │   ├── vector_store.py # Pinecone adapter
│   │       │   ├── speech.py       # speech provider implementations
│   │       │   └── mcp/            # allowlisted MCP client/tools (later)
│   │       └── database/
│   │           ├── session.py      # PostgreSQL connection/session
│   │           ├── tables.py       # SQLAlchemy table models
│   │           └── base.py         # shared database metadata
│   └── tests/
│       ├── unit/
│       ├── integration/
│       └── api/
├── frontend/
│   ├── README.md                   # frontend setup and run instructions
│   └── src/                        # one simple chat UI first
├── docs/
│   ├── architecture/               # architecture plan and decisions
│   ├── data/                       # dataset/source cards, no private data
│   └── runbooks/                   # deploy/backup/recovery notes
├── scripts/
│   ├── ingest_knowledge.py         # repeatable knowledge ingestion entry point
│   └── evaluate_vision.py          # model evaluation entry point (later)
├── ml/
│   └── vision/
│       ├── README.md               # dataset instructions and model limits
│       ├── configs/                # training settings
│       └── src/                    # training/evaluation code (later)
├── .gitignore
├── README.md                       # what it is, setup, run, roadmap
└── LICENSE                         # choose an appropriate license
```

The tree shows the **eventual locations**. You do not need to implement every folder in the first week. Add the files in these locations when each feature arrives, and keep the names stable.
