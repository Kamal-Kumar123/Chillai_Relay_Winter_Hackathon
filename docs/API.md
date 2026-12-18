# API Documentation

Base URL: `/api/v1`  
Interactive OpenAPI: `http://localhost:8000/docs`

## System
- `GET /health` — Health + LLM / weather / auth provider fields  
- `GET /health/dependencies` — DynamoDB + LLM dependency checks  

## Auth
- `GET /auth/config` — Public auth config (Google client id flag)  
- `POST /auth/google` — Google credential → JWT session  
- `POST /auth/dev-login` — Dev login (when `DEV_AUTH_ENABLED`)  
- `GET /auth/me` — Current user  
- `PATCH /auth/me` — Update display name  
- `GET /auth/organisations` — List organisations  
- `POST /auth/coordinator-request` — Request coordinator role  
- `GET /auth/coordinator-requests` — Pending requests (coordinator)  
- `POST /auth/coordinator-requests/{user_id}/approve`  
- `POST /auth/coordinator-requests/{user_id}/reject`  

## Inventory
- `GET /inventory` — List inventory  
- `POST /inventory` — Create inventory item  
- `GET /inventory/summary` — Summary  
- `GET /inventory/{id}` — Get item  
- `PATCH /inventory/{id}` — Update item  
- `POST /inventory/{id}/withdraw` — Withdraw  

## Requests
- `POST /requests/extract` — AI multilingual extraction (`extraction_mode`, `provider`)  
- `POST /requests` — Create request  
- `GET /requests` — List requests  
- `GET /requests/{id}` — Get request  
- `PATCH /requests/{id}` — Update request  
- `POST /requests/{id}/confirm` — Confirm (notifies coordinator)  
- `POST /requests/{id}/cancel` — Cancel  

## Kits
- `GET /kits/templates` — Kit templates  
- `POST /kits/calculate` — Feasibility vs available inventory  

## Allocations
- `POST /allocations/generate` — Generate plan (CP-SAT / greedy)  
- `GET /allocations` — List plans  
- `GET /allocations/{id}` — Get plan  
- `POST /allocations/{id}/approve` — Atomic approve (reserve + assignments)  
- `POST /allocations/{id}/reject` — Reject  
- `POST /allocations/{id}/explain` — AI explanation (uses live weather risk)  

## Assignments
- `GET /assignments` — List assignments  
- `GET /assignments/available-volunteers` — Volunteers for driver assign  
- `POST /assignments/{id}/assign` — Coordinator assigns volunteer  
- `POST /assignments/{id}/claim` — Claim (volunteer)  
- `POST /assignments/{id}/pickup` — Pickup  
- `POST /assignments/{id}/deliver` — Deliver (notifies NGO)  
- `POST /assignments/{id}/confirm` — Confirm receipt (NGO / coordinator)  
- `POST /assignments/{id}/cancel` — Cancel  
- `POST /assignments/{id}/report-disruption` — Disruption (+ replan proposal)  

## Weather
- `GET /weather/{location}` — Forecast + risk  
- `POST /weather/refresh` — Force-refresh all locations  
- `POST /weather/simulate` — Demo-only scenario inject  

## Replanning
- `POST /replanning/generate` — Generate from high/severe weather  
- `GET /replanning` — List proposals  
- `GET /replanning/{id}` — Get proposal  
- `POST /replanning/{id}/approve` — Cancel affected + release stock  
- `POST /replanning/{id}/reject` — Reject  

## Knowledge (chatbot)
- `GET /knowledge/status` — Groq/model health + index chunk count  
- `GET /knowledge/documents` — Indexed documents  
- `DELETE /knowledge/documents/{filename}` — Delete doc + refresh BM25  
- `POST /knowledge/upload` — Upload PDF/DOCX/TXT/MD (same name = replace)  
- `GET /knowledge/files/{filename}` — Download source file  
- `POST /knowledge/search` — One-shot grounded answer (no session)  
- `POST /knowledge/sessions` · `GET /knowledge/sessions` · `DELETE /knowledge/sessions/{id}`  
- `GET /knowledge/sessions/{id}/messages`  
- `POST /knowledge/sessions/{id}/chat` — SSE (`token`/`done`) or JSON if `stream: false`  

## AI
- `POST /ai/orchestrate` — Agent orchestration  
- `POST /ai/explain` — Explain allocation  

## Analytics
- `GET /analytics/overview` — Overview metrics  
- `GET /analytics/fulfilment` — Fulfilment data  
- `POST /analytics/benchmark` — Greedy vs CP-SAT  

## Notifications
- `GET /notifications` — List (user + organisation inbox)  
- `PATCH /notifications/{id}/read` — Mark read  
