# Chillai Relay — Live Demo Script (English)

**URL:** https://d1vzyum9ihe7bs.cloudfront.net/  
**Audience:** judges / mentors · **Length:** ~4–5 minutes (trim Knowledge if short on time)

---

## Pre-demo checklist
1. Hard-refresh CloudFront (`Ctrl+Shift+R`).
2. API healthy (`llm_provider=groq`).
3. Google accounts ready: **Collection Centre**, **NGO**, **Coordinator**, **Volunteer**.
4. Collection Centre: set hub location under **Settings** (e.g. Sonamarg) before adding stock.
5. Prefer small quantities (e.g. 10–20) so numbers stay easy to explain.

---

## End-to-end story (say this once up front, ~20s)

> Chillai Relay connects **collection centres**, **NGOs**, **coordinators**, and **volunteers** for winter relief in Kashmir. Stock is recorded at hubs, NGOs state demand with AI help, the coordinator optimises allocation, volunteers deliver, and **weather-aware replanning** can pause risky runs and free stock when conditions turn severe.

---

## Timed walkthrough

### 0:00 — Landing (15s)
- Open the live URL → four innovations → **Enter Dashboard** → Google Sign-in.

### 0:20 — Collection Centre: stock in (30s)
1. Sign in as **Collection Centre**.
2. **Settings** → choose Kashmir hub → **Save location** (map pin = this centre).
3. **Inventory → Add Donation** (e.g. 20× blanket) → optional email receipt / copy text.
4. Point out: this centre only sees **its own** inventory (tenant isolation).

### 0:50 — NGO: AI request → confirm (50s)
1. Sign in as **NGO Partner**.
2. **Requests → New Request**.
3. Paste a natural-language need, e.g.  
   *“We need 5 blankets in the Sonamarg region by end of day — urgent.”*
4. AI extracts a **structured JSON-style request** (category, quantity, region/destination, timing/urgency).
5. Status starts as **`pending_confirmation`**.
6. Review lines → **Confirm** if correct, or **edit then Confirm** if AI missed something.  
   *(Confirm = lock demand for the planner; Cancel = discard.)*
7. Note: each NGO only sees **its own** requests.

### 1:40 — Coordinator: Planner + algorithms + explainability (70s)
1. Sign in as **Coordinator**.
2. Open **Planner**.
3. Choose algorithm:
   - **Greedy** — fast first-fit / priority cut; simple and quick; not always globally best.
   - **CP-SAT** (*Constraint Programming — Satisfiability*, Google OR-Tools) — searches a better match under constraints (more fulfilment, less waste); a bit slower, smarter.
4. **Generate Plan** (you can regenerate with the other algorithm to compare).
5. **What to check on the plan**
   - Allocation lines: category, qty, request id, **pickup centre / location**, inventory batch id.
   - If one request needs **multiple inventory batches** or **multiple centres**, the planner shows **multiple lines**.
   - **Shortages** appear in the plan if demand cannot be fully met.
6. Click **Explain** — AI explains *why* this plan works (priorities, fit, shortages), not only “plan created”.
7. **Approve** or **Reject**.  
   - **Approve** → stock is **reserved** and **open assignments** are created for volunteers.

### 2:50 — Assignments: who drives? (25s)
1. Open **Assignments**.
2. New runs show **open** / “No driver assigned yet”.
3. Two ways to bind a driver:
   - **Coordinator:** Select volunteer → **Assign Driver** (fixed assignment).
   - **Volunteer self-claim:** leave open; first volunteer to **Claim** gets it.
4. Rules to say out loud:
   - Nothing assigned → status **`open`** → visible to **all** volunteers on the Open board; anyone can Claim.
   - Assigned or Claimed → status **`claimed`** → disappears from others’ Open list; only that volunteer’s **My Tasks**.

### 3:15 — Volunteer delivery → NGO receipt (35s)
1. Sign in as **Volunteer** → **Volunteer** page.
2. **Open** → **Claim** (if not pre-assigned) → **My Tasks**.
3. **Confirm Pickup** (collected from the centre) → **Deliver** (arrived at NGO).
4. System already knows **which NGO / destination** the run belongs to.
5. Sign in as **NGO** → **Assignments** → **Confirm Receipt**.
6. Request loop for that demand is **complete** (delivered counts / fulfilment update).

> **Scope note (if asked):** portal ends at **NGO receipt**. Last-mile distribution to individual families is the NGO’s ground work — intentionally outside this Winter Hacks boundary.

### 3:50 — Weather-aware replanning (40s) ⭐
1. **Weather** → show live Open-Meteo risk, or **Simulate severe snowfall** (demo control).
2. Dashboard / Replanning banner shows **HIGH / SEVERE**.
3. **Replanning → Generate Proposal** (once is enough).
4. Proposal lists **open/claimed** assignments at risk.
5. Coordinator **Approve** → those runs are **cancelled**, **reserved stock is released**.
6. Then **Planner → Generate → Approve** again for a **fresh** plan when it is safe to move.

*(If you accidentally Generate Proposal twice: Approve one, **Reject** the duplicate pending card.)*

### 4:30 — Close (15s)
- Dashboard / Analytics snapshot.
- One-liner: *“Live CloudFront UI + EC2 API — AI request extract, optimised allocation with explainability, volunteer last-mile to NGO, and weather replanning.”*

---

## One-page flow (cheat sheet)

```
Centre: set location → add stock
    ↓
NGO: AI extract → review → Confirm request
    ↓
Coordinator: Planner (Greedy | CP-SAT) → Explain → Approve
    ↓
Assignments open → Assign Driver  OR  Volunteer Claim
    ↓
Volunteer: Pickup → Deliver
    ↓
NGO: Confirm Receipt  →  request complete
    ↓ (if weather turns bad)
Replanning: Generate → Approve → stock free → Planner again
```

---

## Optional Knowledge insert (~30s, if time)
- **Knowledge** → New chat → Sphere question, e.g.  
  *“Minimum covered floor area per person in emergency shelter standards?”*  
- Show grounded answer + citation chip.

**Avoid:** IFRC kit contents questions (PDF text not reliable).

---

## Talking points (judges)
- **Isolation:** centre stock and NGO requests are tenant-scoped.
- **AI where it helps:** request extraction + plan **explainability** + Knowledge RAG.
- **Optimisation choice:** Greedy vs CP-SAT, visible shortages, multi-centre / multi-batch lines.
- **Human control:** Confirm request, Approve plan, Assign or Claim, Confirm receipt, Approve replan.
- **Winter-specific:** Open-Meteo risk + replan cancels risky open/claimed runs and releases inventory.
