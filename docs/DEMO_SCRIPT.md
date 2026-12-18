# Demo Script (~3–4 minutes)

## Setup (pre-demo)
1. DynamoDB Local running (`docker-compose up -d`)
2. Backend running (`uvicorn app.main:app --port 8000`)
3. Frontend running (`npm run dev`)
4. `.env`: `WEATHER_PROVIDER=open_meteo`, `LLM_PROVIDER=groq` + valid `GROQ_API_KEY` (or Bedrock/Ollama)
5. Google OAuth client configured (`GOOGLE_CLIENT_ID` / `VITE_GOOGLE_CLIENT_ID`)

## Recommended sequence

### 0:00 — Landing (15s)
- Four innovations → Enter Dashboard → Google Sign-in

### 0:20 — Collection Centre stock (25s)
- Role: Collection Centre → Inventory → Add donation  
- Show Dashboard Available / Donations rise

### 0:45 — NGO AI request (45s)
- Role: NGO → Requests → New  
- Paste Hinglish needs → **Extract** (show AI badge)  
- Destination from centres list → Submit → Confirm  
- Optional: Knowledge chat (Hinglish question + citation chip opens PDF page)

### 1:30 — Coordinator plan (50s)
- Weather: live Open-Meteo risk for Srinagar / Gulmarg  
- Planner → CP-SAT **Generate** → allocation lines → **Explain** → **Approve**  
- Note NGO notification for new assignment

### 2:20 — Volunteer delivery (40s)
- Volunteer → Claim → Confirm Pickup → Mark Delivered  
- NGO → Assignments → **Confirm Receipt**

### 3:00 — Weather disruption (30s)
- Weather → **Severe Snowfall** (demo-only) → Replanning → Generate → Approve  
- Or: Volunteer **Report Disruption** (auto proposal)  
- Show stock released; Dashboard / Analytics update

### 3:30 — Close
- Analytics benchmark (greedy vs CP-SAT) optional  
- Settings shows live LLM / weather providers  

## Talking points
- Atomic approve + concurrent claim safety  
- Live weather vs labeled Simulate  
- Groq now / Bedrock ready when quota allows  
