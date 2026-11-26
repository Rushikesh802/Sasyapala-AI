# SASYAPĀLA AI — Simple Solo Build Plan

**For:** A beginner building this project alone  
**Long-term design:** `SASYAPALA_AI_SYSTEM_ARCHITECTURE.md`  
**Plan:** Build one small working version first, then add features one at a time.

## The simple goal

First make a basic app where a user can type a question and get an answer. After that works, add Marathi, saved chat, trusted agriculture information, image classification, and voice. You do **not** need to build the full architecture at the beginning.

A sensible first release is a small demo, not an agriculture expert. Use a small approved set of crop information, explain limitations, and ask a local agriculture expert to review answers before anyone relies on them.

## Build in this order

```mermaid
flowchart LR
  A[1. Run a tiny API] --> B[2. Text question and answer]
  B --> C[3. Simple chat screen]
  C --> D[4. Marathi answers]
  D --> E[5. Save conversations]
  E --> F[6. Answers from your agriculture notes]
  F --> G[7. Crop image classification]
  G --> H[8. Voice conversation]
  H --> I[9. Improve and deploy]
```

Do each step only after the previous one works. Keep the app in one simple backend project at first. Add services like Redis, MCP and separate workers only when you have a clear need.

## Step 1 — Set up and run a tiny FastAPI app

**Learn/build:** Python basics, virtual environment, FastAPI route, JSON request/response.

- Create a project folder and a small FastAPI application.
- Add `GET /health` that returns `{"status":"ok"}`.
- Add `POST /chat` that accepts a message and returns a temporary fixed reply.
- Keep a `.env.example`; never put API keys in code or upload them to Git.

**Done when:** You can start the app and send a request to both endpoints. This first reply can be hard-coded; that is intentional.

## Step 2 — Make text chat answer a real question

**Learn/build:** calling one LLM provider from the backend, timeouts, errors, and basic prompt instructions.

- Replace the fixed reply with a model call using an API key stored in an environment variable.
- Send the user's message and ask for a concise, helpful answer.
- Add a clear fallback for missing key, provider error, or timeout.
- For now, use a simple request/response; do not add agents or streaming yet.

**Done when:** A typed question reaches the backend and a model answer comes back, and provider failures show a friendly error.

**Safety:** Until trusted agricultural sources are connected, label this as an early demo. Do not present unverified pesticide doses or claim expert diagnosis.

## Step 3 — Add a very simple chat screen

**Learn/build:** one frontend page, sending JSON to FastAPI, showing messages and loading/error states.

- Make a basic page with message history, text box, send button and loading indicator.
- Show the user's text and the assistant's reply.
- Handle empty messages and failed requests.
- Start with a simple web page or the client platform you already know. Avoid building both a mobile app and web app at once.

**Done when:** You can use the project without a REST client or command line.

## Step 4 — Make Marathi the first supported language

**Learn/build:** Unicode text, locale field, Marathi prompts and manual quality review.

- Add `locale: "mr-IN"` to the chat request and response.
- Ask the model to answer in clear Marathi when Marathi is selected.
- Add a language selector only if you need it; initially Marathi can be the default.
- Try Devanagari typing, common misspellings and mixed Marathi/English phrases.
- Ask a Marathi speaker to review a small set of responses.

**Done when:** Marathi questions and answers work in the chat screen. Keep text chat as a permanent way to use the app, even after voice is added.

## Step 5 — Save chat history with PostgreSQL

**Learn/build:** tables, migrations, database connection, basic ownership.

- Add PostgreSQL and save conversations and messages.
- Start with a small schema: `conversations` and `messages`; add user accounts only when needed for your demo/pilot.
- Add endpoints to list and retrieve a conversation.
- Keep database credentials out of source control. Check that one user cannot retrieve another user's conversation before opening the app to others.

**Done when:** Restarting the backend does not erase chat history, and each conversation can be loaded again.

**Keep it simple:** Do not add Redis yet. PostgreSQL is enough for the first chat application.

## Step 6 — Ground answers in a small set of agriculture information

**Learn/build:** retrieval-augmented generation (RAG), source links, chunking and retrieval quality.

- Ask an agriculture expert to help choose a few trusted, rights-cleared Marathi sources or FAQs.
- Start with a small, manually prepared set of documents/FAQs. Keep each source's title, organization, date and link.
- Retrieve relevant passages for a question and include only those passages as evidence for the answer.
- Return source links and say when the information does not answer the question.
- Add **Pinecone** only after a basic local retrieval prototype works. Then move vectors to a Pinecone development index and test that results are still relevant.
- Add **LangChain** only where it helps connect the model, embeddings and retriever. Keep the flow understandable.

**Done when:** For a small test set, answers use the right source, citations point to it, and unsupported questions get an honest “I could not find reliable guidance” response.

**Do not scale the content yet:** A few reviewed sources are better than a large pile of unverified documents.

## Step 7 — Organize the working chat flow with LangGraph

**Learn/build:** graph nodes, state, conditional paths and simple tests.

- First draw the flow on paper: receive question → find sources → write answer → check safety/evidence → respond.
- Put those steps into a small **LangGraph** workflow only after the plain text/RAG flow works.
- Keep state small: request ID, message, locale, retrieved sources, answer and safety result. Do not put API keys, images, audio or unnecessary personal data in it.
- Add one fallback path for retrieval/model failure.

**Done when:** The same text questions still work, and you can understand each graph step by reading the code.

**Keep scope small:** A single graph is enough. You do not need a multi-agent system.

## Step 8 — Add crop image upload and classification

**Learn/build:** file uploads, image validation, classification models and uncertainty.

- Begin only after text/RAG works. Ask an agronomist to define a very small supported crop and disease list.
- Use a small, licensed and correctly labeled dataset. Do not assume a public dataset represents local field photos.
- Train/evaluate a classifier or begin with a clearly labeled prototype model; record its limits.
- Add image upload with file size/type checks. For a local demo, you can start with a simple upload endpoint; add private object storage and short-lived upload links when deploying.
- Return a possible class only when the model passes an expert-set confidence/quality rule. Otherwise say “uncertain” and ask for a clearer photo or expert help.
- Explain that this is classification only: no marking the affected region, severity score or guaranteed diagnosis.

**Done when:** Supported test images return a class and unclear/out-of-scope images return unknown. An agricultural expert has reviewed the pilot labels and wording.

## Step 9 — Add real-time voice last

**Learn/build:** WebSockets, streaming audio, speech recognition (ASR), text-to-speech (TTS), interruptions and network failure.

- Keep the text chat available; voice is another way to ask and hear answers.
- First test a short Marathi speech-to-text request and spoken answer separately.
- Choose a speech provider after checking Marathi support, cost, latency and data terms; evaluate BHASHINI and other available options.
- Add a voice session that streams audio to speech recognition, sends the final transcript through the same text/RAG workflow, and streams the answer to speech output.
- Show the transcript, provide stop/interrupt control, and fall back to text if the network or speech service fails.
- Do not store raw audio by default. Ask for consent before retaining transcripts or media.

**Done when:** You can start a Marathi voice turn, see its transcript, hear the grounded answer, interrupt it, and continue by typing if voice fails.

## Step 10 — Add monitoring, MCP and deployment when you need them

These are later steps; do not make them prerequisites for your first working demo.

- **LangSmith:** Add tracing/evaluation after your basic chat flow is understandable. Redact private data; do not record raw images/audio.
- **MCP:** Add only when you have one useful external source/tool, such as an approved weather service. Start read-only, with fixed allowed tools and timeouts. RAG from a few static documents does not need MCP.
- **Redis:** Add for realtime session coordination, rate limiting or queues when the simple app has a measured need. Do not use it as the only store for conversations.
- **Object storage:** Add private object storage when image/audio uploads need durable, managed storage. Keep uploaded data private and define deletion.
- **Deployment:** Deploy a small version to a low-cost service after local development works. Keep secrets in the hosting platform, use HTTPS, backups and a way to roll back.

**Done when:** You can see errors and usage, stop runaway costs, restore important data, and explain how user data is stored and deleted.

## A beginner-friendly project layout

Start with fewer folders. Split code only when files become hard to navigate.

```text
sasyapala-ai/
├── app/
│   ├── main.py          # FastAPI app and routes
│   ├── chat.py          # chat flow
│   ├── database.py      # PostgreSQL connection and queries (later)
│   ├── knowledge.py     # source retrieval (later)
│   └── settings.py      # environment configuration
├── frontend/            # one simple chat screen
├── data/                # only approved demo material; never secrets or private uploads
├── tests/               # small checks for important behavior
├── .env.example         # variable names, no real keys
├── .gitignore
└── README.md
```

Later, when the project grows, split into the larger repository structure from the architecture document.

## What to learn while building

Learn each topic just before using it:

1. Python functions, dictionaries, exceptions and virtual environments.
2. HTTP, JSON and FastAPI routes.
3. Environment variables and Git basics.
4. A simple frontend request and response.
5. SQL and PostgreSQL migrations.
6. Embeddings, retrieval and citations.
7. LangChain and then LangGraph basics.
8. Image classification and model evaluation.
9. WebSockets and streaming audio.
10. Deployment, security and monitoring.

You do not need to master all of these before starting. Build a small feature, understand it, then continue.

## Simple weekly routine

For each feature, repeat this cycle:

1. Write down one behavior you want (for example, “send Marathi text and show an answer”).
2. Build the smallest version of that behavior.
3. Try a normal case, a bad-input case and a failure case.
4. Ask a knowledgeable person to review agriculture or Marathi content where applicable.
5. Save the working version in Git before starting the next feature.

## First month suggestion

This is a flexible guide, not a deadline:

- **Week 1:** Python setup, FastAPI health endpoint and fixed-response `/chat`.
- **Week 2:** Connect a model and show text chat on a simple screen.
- **Week 3:** Marathi language handling and basic PostgreSQL chat history.
- **Week 4:** Add a tiny set of approved agriculture notes and source links.

After that, spend time making the text answers reliable before beginning image classification. Add voice only after the text workflow is stable.

## Beginner rules that prevent wasted effort

- Do not build every architecture component at once.
- Do not begin with multiple agents, Kubernetes, microservices or elaborate cloud infrastructure.
- Do not add image or voice features before a working text chat exists.
- Do not claim disease detection quality without local, held-out image evaluation and expert review.
- Do not provide pesticide dosage from an unverified model answer.
- Do not upload passwords, API keys, private farmer records or unlicensed datasets to Git.
- Keep a short list of what works, what is broken and the next one feature to build.

## What counts as a useful first milestone

Your first milestone is intentionally small: a person can open the app, type a Marathi agriculture question, receive a response, and see a short source link from a few reviewed notes. No image upload, voice, Pinecone, Redis or MCP is required for that first demonstration. Add those later in the order above.

For the full target design, technical references and production considerations, see `SASYAPALA_AI_SYSTEM_ARCHITECTURE.md`.
