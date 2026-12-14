# Demo Script (3 minutes)

## Setup (pre-demo)
1. DynamoDB Local running
2. Backend running (`uvicorn app.main:app`)
3. Frontend running (`npm run dev`)
4. Demo data seeded
5. Ollama running with qwen3:8b (optional)

## Demo Flow

### 0:00 — Landing Page (15s)
- Show landing page with 4 innovations
- Click "Enter Dashboard"

### 0:15 — Login as Coordinator (10s)
- Select "Relief Coordinator" role
- Dashboard loads with live metrics

### 0:25 — Dashboard Overview (20s)
- Point out inventory, requests, weather risk
- Show recent activity

### 0:45 — AI Extraction (45s)
- Navigate to Requests → New
- Type: "Bhai, yahan 5 bachon ke liye jackets chahiye aur 3 elderly logon ke liye blankets"
- Click Extract → Show AI-extracted structured data
- Point out missing size field
- Edit and confirm

### 1:30 — Allocation Planning (45s)
- Navigate to Planner
- Click "Generate Plan" (CP-SAT)
- Show allocations, shortages, metrics
- Click "Explain" for AI explanation
- Approve the plan → Show atomic transaction

### 2:15 — Volunteer Claim (20s)
- Switch to Volunteer role
- Claim an assignment
- Show concurrency protection

### 2:35 — Weather Replanning (25s)
- Switch back to Coordinator
- Simulate "Severe Snowfall"
- Generate replanning proposal
- Show affected assignments
- Approve replanning

### 3:00 — End
