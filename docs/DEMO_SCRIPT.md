# Demo Script (~3–4 minutes) — Live

**URL:** https://d1vzyum9ihe7bs.cloudfront.net/

## Setup (pre-demo)
1. Confirm live health: API returns healthy with `llm_provider=groq`
2. Hard-refresh the CloudFront UI (`Ctrl+Shift+R`)
3. Have Google accounts ready for: Collection Centre, NGO, Coordinator, Volunteer (or one coordinator + switch roles if bootstrap allows)
4. Knowledge: use Sphere PDF questions only (IFRC kit PDF text is garbled — skip kit-contents Q)
5. Groq quota: avoid extra orchestrate spam during Knowledge segment

## Recommended sequence

### 0:00 — Landing (15s)
- Four innovations → Enter Dashboard → Google Sign-in as **Coordinator** (or start as Centre)

### 0:20 — Collection Centre stock (25s)
- Sign in as **Collection Centre** → Inventory → Add donation (small qty, e.g. 20 blankets)  
- Point out: this centre only sees **its own** stock (isolation)

### 0:45 — NGO AI request (40s)
- Sign in as **NGO** → Requests → New  
- Paste Hinglish needs → **Extract** (AI badge)  
- Destination from centres → Submit → Confirm  
- Note: NGO only sees **own** requests

### 1:25 — Knowledge chatbot (35s) ⭐
- Knowledge → **New chat**  
- Ask: *“Minimum covered floor area per person in emergency shelter standards?”*  
- Show **3.5 m²** answer + blue **p.N** citation → click opens PDF page  
- Optional Hinglish: *“Cold climate me clothing aur blankets ke liye NFI guidance?”*

### 2:00 — Coordinator plan (45s)
- Weather: Open-Meteo risk for a Kashmir site (show **LOW** temp when cold)  
- Planner → CP-SAT **Generate** → lines → **Explain** → **Approve**

### 2:45 — Volunteer delivery (30s)
- Volunteer → Claim → Confirm Pickup → Mark Delivered  
- NGO → Assignments → **Confirm Receipt**

### 3:15 — Weather disruption (25s)
- Weather → **Severe Snowfall** (demo-only) → Replanning → Generate → Approve  
- Or Volunteer **Report Disruption**  
- Show stock released

### 3:40 — Close (10s)
- Analytics / Dashboard snapshot  
- “Fully live: CloudFront UI + EC2 API + Groq Knowledge RAG”

## Safe Knowledge questions (use these)
1. Minimum covered floor area per person in emergency shelter standards?  
2. Cold climate me clothing aur blankets ke liye non-food items guidance kya hai?  
3. Household cooking utensils non-food items standard kya kehta hai?  

**Avoid:** Gulmarg-specific Qs; “IFRC shelter kit item list” (PDF text not extractable).

## Talking points
- Org isolation: NGO ↔ NGO, Centre ↔ Centre  
- RAG grounded answers + page citations (minimal hallucination)  
- Live weather + labeled Simulate for disruption demo  
- Atomic approve + concurrent claim safety  
- Groq for AI; Bedrock path kept for later AWS quota  
