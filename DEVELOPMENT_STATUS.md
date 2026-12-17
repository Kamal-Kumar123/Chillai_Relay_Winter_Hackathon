# Chillai Relay — Development Status

**Last Updated:** December 17, 2026

## Overall

| Area | Status |
|------|--------|
| Sections 0–6 product flow | ✅ Complete (local) |
| Google auth + JWT roles | ✅ Complete |
| Groq / Bedrock / Ollama switch | ✅ Complete |
| Live Open-Meteo + demo simulate | ✅ Complete |
| Live CloudFront / EC2 push of latest polish | ⏳ On demand (local-first) |

## Phase Completion

| Phase | Description | Status |
|-------|-------------|--------|
| Phase 0 | Environment Verification | ✅ Complete |
| Phase 1 | Project Foundation | ✅ Complete |
| Phase 2 | Database & Business Entities | ✅ Complete |
| Phase 3 | Core Frontend | ✅ Complete |
| Phase 4 | AI Integration (multi-provider) | ✅ Complete |
| Phase 5 | Kit Allocation | ✅ Complete |
| Phase 6 | Distributed System Reliability | ✅ Complete |
| Phase 7 | Weather & Replanning | ✅ Complete |
| Phase 8 | AI Enhancements (explain, RAG, agent tools) | ✅ Complete |
| Phase 9 | Analytics & UI Polish | ✅ Complete |
| Phase 10 | AWS Deployment Readiness (SAM + EC2 path) | ✅ Complete |
| Phase 11 | Final Testing & Documentation | ✅ Complete |

## Feature Status (flow sections)

### 0 — Auth
- [x] Google Sign-in + JWT sessions
- [x] Roles: Collection Centre, NGO, Coordinator, Volunteer
- [x] Coordinator bootstrap emails + Settings approval requests
- [x] Profile display-name update

### 1 — Collection Centre / Inventory
- [x] Add / edit / withdraw stock
- [x] Centre / location stock + map
- [x] Donor receipt share (email / SMS helpers)

### 2 — NGO AI + Knowledge
- [x] Multilingual extract (AI + keyword fallback badge)
- [x] Destination / deadline save; confirm → coordinator notify
- [x] Cancel request; centres destination pick; Knowledge tip
- [x] Knowledge upload / search (BM25 RAG + inline cites)

### 3 — Coordinator Planner
- [x] Live weather risk (HIGH/LOW/…) + Refresh live
- [x] Generate plan CP-SAT / greedy; allocation line items
- [x] Explain (weather-aware); Approve reserve + assignments
- [x] NGO assignment notification; Reject → regenerate

### 4 — Volunteer Delivery
- [x] Open board → Claim (NGO notify) → Pickup → Deliver
- [x] NGO Confirm receipt → delivered counts
- [x] Report disruption → release stock + coord notify + replan proposal
- [x] Coordinator Assign Driver; cancel ownership rules

### 5 — Weather Replanning
- [x] Generate / approve / reject proposals
- [x] Approve cancels open/claimed + releases inventory
- [x] Disruption auto-creates proposal; high-risk UI CTA
- [x] Simulate = demo-only; normal path = Open-Meteo

### 6 — Supporting
- [x] Dashboard (live totals from DB)
- [x] Assignments track
- [x] Analytics + greedy vs CP-SAT benchmark
- [x] Notifications (event-driven; empty = no events yet)
- [x] Settings (profile + coordinator access + live AI/weather status)
- [x] Kits feasibility UI

### P2 — Optional (not required)
- [ ] Advanced map features beyond centres map
- [ ] Exportable reports
- [ ] Extra languages beyond HI/EN/Hinglish extraction
- [ ] Advanced scheduling

## Real vs demo knobs

| Component | Default behaviour |
|-----------|-------------------|
| Inventory / requests / plans / deliveries | Real DynamoDB writes |
| Dashboard / analytics / notifications | Computed / event-driven from DB |
| Weather | Live Open-Meteo; **Simulate** is labeled demo |
| LLM | Groq when key + `ALLOW_CLOUD_LLM`; else fallbacks / Ollama / Bedrock |
| Orgs / RAG corpus | Seeded fictional orgs + demo knowledge files |
| DynamoDB | Local `:8001` in development |

## Known Limitations

1. DynamoDB Local needs Docker  
2. Empty `GROQ_API_KEY` → AI uses keyword / deterministic fallbacks  
3. Bedrock requires AWS quota + `LLM_PROVIDER=bedrock`  
4. `DEV_AUTH_ENABLED` still allows test/dev login headers locally  
5. SNS / Cognito appear in SAM docs; app runtime uses Google JWT + local notifications  
6. Organisations are fictional demo entities  

## AI Tools Used

See [docs/AI_TOOLS_USED.md](docs/AI_TOOLS_USED.md).

## Third-Party Libraries

See `backend/requirements.txt` and `frontend/package.json`.
