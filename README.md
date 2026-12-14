# ❄️ Chillai Relay — Intelligent Winter Relief Orchestration System

> **Every donation matters. Every hour of cold matters more.**

An AI-powered humanitarian logistics platform that connects donation centres, NGOs, shelters, volunteers, and relief coordinators to optimise winter supply distribution in Kashmir, India.

**Team:** Code Warriors  
**Competition:** Winter Hacks 2026 × AWS Builder Center  
**Domain:** Humanitarian logistics, winter relief, AI & distributed systems

---

## 🎯 Problem Statement

During **Chillai Kalan** (the harshest 40 days of winter in Kashmir), temperatures drop below -10°C. Thousands of families need blankets, jackets, and winter essentials. But traditional relief distribution is:
- **Fragmented** — Donations scattered across centres with no unified view
- **Weather-disrupted** — Severe snowfall blocks roads during peak need
- **Inequitable** — Without coordination, some areas get duplicates while others get nothing

## 💡 Four Core Innovations

| Innovation | Description |
|---|---|
| 🧠 **AI Needs Extraction** | Multilingual NLP (Hindi/English/Hinglish) to extract structured relief requirements |
| 📦 **Winter Kit Optimization** | CP-SAT optimizer assembles complete compatible winter kits prioritizing vulnerable populations |
| 🔒 **Atomic Transactions** | DynamoDB TransactWriteItems ensures zero duplicate reservations or partial mutations |
| 🌨️ **Weather-Aware Replanning** | Real-time weather intelligence triggers dynamic replanning with coordinator approval |

## 🏗️ Architecture

```
React + TypeScript ──HTTP──▸ FastAPI + Uvicorn
                              ├── Pydantic Validation
                              ├── Inventory Service
                              ├── Relief Request Service
                              ├── Allocation Engine (Greedy + CP-SAT)
                              ├── Reservation Service (DynamoDB Transactions)
                              ├── Weather Service (Open-Meteo + Fixtures)
                              ├── AI Layer (Ollama + Qwen3 8B)
                              ├── RAG Pipeline (BM25 + PyPDF)
                              └── DynamoDB Local
```

## 🛠️ Tech Stack

**Frontend:** React 19, TypeScript, Vite, Tailwind CSS, TanStack Query, Zustand, Recharts, Leaflet  
**Backend:** Python 3.11, FastAPI, Pydantic V2, Boto3  
**AI:** Ollama (Qwen3 8B), BM25 RAG, Strands Agents SDK  
**Optimization:** Google OR-Tools CP-SAT  
**Database:** DynamoDB Local (Docker) → DynamoDB (Production)  
**Weather:** Open-Meteo API + Local Fixtures  
**AWS:** Lambda, API Gateway, Bedrock, Cognito, S3, EventBridge, SNS, SAM

## 📋 Prerequisites

- Python 3.11+
- Node.js 18+
- Docker
- Ollama (with qwen3:8b model)
- Git

## 🚀 Quick Start

### 1. Clone & Setup
```bash
cd Chillai_Relay_Winter_Hacks
```

### 2. Start DynamoDB Local
```bash
docker-compose up -d
```

### 3. Backend Setup
```bash
cd backend
cp .env.example .env
pip install -r requirements.txt
```

### 4. Seed Demo Data
```bash
cd ..
python scripts/seed_demo_data.py
```

### 5. Build RAG Index
```bash
python scripts/build_rag_index.py
```

### 6. Start Backend
```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

### 7. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### 8. Ollama (Optional for AI features)
```bash
ollama pull qwen3:8b
ollama serve
```

### Access
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- DynamoDB Local: http://localhost:8001

## 🧪 Running Tests

```bash
cd backend
python -m pytest tests/unit/ -v
python scripts/test_concurrency.py
python scripts/benchmark_allocator.py
```

## 🔐 Security

- Role-based authorization (Coordinator, NGO, Donor, Volunteer)
- DynamoDB conditional writes + optimistic concurrency
- Input validation via Pydantic V2
- Cloud LLM blocked in development mode
- No OpenAI/paid APIs used in development

## 📊 API Documentation

Full OpenAPI docs at http://localhost:8000/docs when running locally.

Key endpoints:
- `POST /api/v1/requests/extract` — AI multilingual extraction
- `POST /api/v1/allocations/generate` — Generate allocation plan
- `POST /api/v1/allocations/{id}/approve` — Atomic approval with transactions
- `POST /api/v1/assignments/{id}/claim` — Concurrency-safe volunteer claims
- `GET /api/v1/weather/{location}` — Weather intelligence
- `POST /api/v1/replanning/generate` — Weather-aware replanning

## 📄 License

MIT — Team Code Warriors, Winter Hacks 2026

## ⚠️ Disclaimers

- All organisations are **fictional** demonstration entities
- Weather thresholds are **demonstration values**, not scientifically validated
- Priority scoring formula is a **prototype** requiring humanitarian validation
- No actual NGO partnerships claimed
