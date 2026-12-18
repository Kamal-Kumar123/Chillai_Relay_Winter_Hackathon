# Chillai Relay — Intelligent Winter Relief Orchestration System

> **Every donation matters. Every hour of cold matters more.**

An AI-powered humanitarian logistics platform that connects collection centres, NGOs, shelters, volunteers, and relief coordinators to optimise winter supply distribution in Kashmir, India.

**Team:** Code Warriors  
**Competition:** Winter Hacks 2026 × AWS Builder Center  
**Domain:** Humanitarian logistics, winter relief, AI & distributed systems

---

## Problem Statement

During **Chillai Kalan** (the harshest 40 days of winter in Kashmir), temperatures drop below -10°C. Traditional relief distribution is fragmented, weather-disrupted, and often inequitable.

## Four Core Innovations

| Innovation | Description |
|---|---|
| **AI Needs Extraction** | Multilingual NLP (Hindi / English / Hinglish) → structured relief requirements |
| **Winter Kit Optimization** | CP-SAT (+ greedy fallback) assembles complete compatible kits |
| **Atomic Transactions** | DynamoDB `TransactWriteItems` — no duplicate reservations or partial mutations |
| **Weather-Aware Replanning** | Live Open-Meteo risk (+ demo simulate) triggers coordinator-approved replans |

## End-to-End Flow

1. **Collection Centre** adds stock → DynamoDB inventory  
2. **NGO** AI-extracts / confirms a request  
3. **Coordinator** checks weather → generates CP-SAT/greedy plan → Approves (reserve + assignments)  
4. **Volunteer** claims → pickup → deliver  
5. **NGO** confirms receipt → delivered counts rise  
6. Disruption / severe weather → **Replanning** cancels at-risk runs & releases stock  
7. **Dashboard / Analytics / Notifications** update from live operational data  

## Architecture

```
Browser (React)
   │
   ├─ local: Vite :5173
   └─ hosted: CloudFront (UI) → CloudFront (API)
                    │
                    ▼
            EC2 FastAPI :8000
                    │
     ┌──────────────┼──────────────┐
     ▼              ▼              ▼
DynamoDB Local   LLM provider   Open-Meteo
  (:8001)      (Groq | Bedrock |  (live weather)
                Ollama)           + fixture simulate
```

**Auth:** Google Sign-in + JWT sessions (4 roles: Collection Centre, NGO, Coordinator, Volunteer)  
**AI:** Requirement extraction · allocation explanation · **Knowledge chatbot** (BM25 + Groq gpt-oss, SQLite chat memory)  
**Future AI:** Amazon Bedrock (`LLM_PROVIDER=bedrock`) when quota allows  

## Tech Stack

| Layer | Stack |
|---|---|
| Frontend | React 19, TypeScript, Vite, Tailwind, TanStack Query, Zustand, Recharts, Leaflet |
| Backend | Python 3.11, FastAPI, Pydantic V2, Boto3, Uvicorn |
| AI | Provider switch: **Groq** (demo/cloud), **Bedrock** (AWS), **Ollama** (offline) |
| Knowledge chat | Groq `openai/gpt-oss-120b` + BM25 + SQLite sessions; extractive fallback on rate-limit |
| RAG | BM25 + PDF/DOCX/TXT/MD upload · delete/replace |
| Optimiser | Google OR-Tools CP-SAT + greedy |
| Data | DynamoDB Local → DynamoDB (prod path) |
| Weather | Open-Meteo (live) + labeled demo simulate |
| Auth | Google OAuth + JWT |

## Prerequisites

- Python 3.11+
- Node.js 18+
- Docker (DynamoDB Local)
- Google OAuth client ID (for Sign-in)
- Optional: Groq API key (for live AI) **or** Ollama `qwen3:8b` **or** Bedrock access

## Quick Start

### 1. Clone
```bash
cd Chillai_Relay_Winter_Hacks
```

### 2. DynamoDB Local
```bash
docker-compose up -d
```

### 3. Backend
```bash
cd backend
cp .env.example .env
# Set GOOGLE_CLIENT_ID, and for AI: GROQ_API_KEY (+ ALLOW_CLOUD_LLM=true)
# Or: LLM_PROVIDER=ollama and run ollama locally
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Orgs are seeded on startup. Optional extra demo stock:
```bash
python scripts/seed_demo_data.py
python scripts/build_rag_index.py
```

### 4. Frontend
```bash
cd frontend
# Set VITE_GOOGLE_CLIENT_ID and VITE_API_BASE_URL if needed
npm install
npm run dev
```

### Access
- Frontend: http://localhost:5173  
- API: http://localhost:8000  
- OpenAPI: http://localhost:8000/docs  
- DynamoDB Local: http://localhost:8001  

## Roles & Key Screens

| Role | Main screens |
|---|---|
| Collection Centre | Inventory, Kits, Dashboard |
| NGO | Requests (AI extract), Assignments (confirm receipt), Knowledge, Kits |
| Coordinator | Weather, Planner, Assignments (assign driver), Replanning, Analytics, Knowledge, Kits |
| Volunteer | Volunteer board (claim → pickup → deliver / disrupt) |

**Supporting:** Dashboard · Notifications · Settings (profile + coordinator access requests)

## Configuration (LLM / Weather)

See `backend/.env.example`:

| Variable | Typical demo value |
|---|---|
| `LLM_PROVIDER` | `groq` (or `bedrock` / `ollama`) |
| `LLM_MODEL` | `openai/gpt-oss-120b` (Groq) or `amazon.nova-micro-v1:0` (Bedrock) |
| `ALLOW_CLOUD_LLM` | `true` for Groq/Bedrock |
| `KNOWLEDGE_LLM_PROVIDER` | `groq` (Knowledge chat — not Bedrock) |
| `KNOWLEDGE_LLM_MODEL` | `openai/gpt-oss-120b` |
| `KNOWLEDGE_EXTRACTIVE_FALLBACK` | `true` — show source excerpts if Groq 429/down |
| `GROQ_API_KEY` | required for Knowledge chat + other AI on EC2/local |
| `WEATHER_PROVIDER` | `open_meteo` (live); `fixture` for offline |
| `DEMO_MODE` | `true` enables Weather **Simulate** (demo-only) |
| `AUTH_PROVIDER` | `google` |

Without a working LLM, extraction / explain / Knowledge chat use **deterministic / extractive fallbacks** (still usable for demos). Put the Groq key in local and EC2 `.env` only — never commit it.

## Tests

```bash
cd backend
python -m pytest tests/unit/ -v
python -m pytest tests/integration/ -v
python scripts/test_concurrency.py
python scripts/benchmark_allocator.py
```

## Security Notes

- Role-based authorization on API routes (not UI-only)
- DynamoDB conditional writes + optimistic concurrency (claims, reservations)
- Pydantic validation on inputs
- Cloud LLM gated by `ALLOW_CLOUD_LLM`
- Weather **Simulate** is demo-only and labeled in the UI

## Docs

| Doc | Content |
|---|---|
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | System architecture |
| [docs/AI_ARCHITECTURE.md](docs/AI_ARCHITECTURE.md) | LLM providers, extraction, RAG |
| [docs/AI_TOOLS_USED.md](docs/AI_TOOLS_USED.md) | Tools used in development & runtime |
| [docs/API.md](docs/API.md) | Endpoint map |
| [docs/DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md) | Judge demo sequence |
| [docs/AWS_DEPLOYMENT.md](docs/AWS_DEPLOYMENT.md) | AWS / SAM notes |
| [DEVELOPMENT_STATUS.md](DEVELOPMENT_STATUS.md) | Feature completion status |

## License

MIT — Team Code Warriors, Winter Hacks 2026

## Disclaimers

- Seed organisations are **fictional** demonstration entities  
- Weather risk thresholds are **prototype** values  
- Priority scoring is a **demo formula**, not a validated humanitarian standard  
- No real NGO partnership is claimed  
- “Simulate weather” is an intentional **demo control**; normal forecasts use live Open-Meteo  
