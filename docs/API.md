# API Documentation

Base URL: `/api/v1`

## Endpoints

### System
- `GET /health` — Health check
- `GET /health/dependencies` — Dependency health

### Auth
- `GET /auth/me` — Current user
- `POST /auth/dev-login` — Dev login
- `GET /auth/organisations` — List organisations

### Inventory
- `GET /inventory` — List inventory
- `POST /inventory` — Create inventory item
- `GET /inventory/summary` — Inventory summary
- `GET /inventory/{id}` — Get item
- `PATCH /inventory/{id}` — Update item
- `POST /inventory/{id}/withdraw` — Withdraw inventory

### Requests
- `POST /requests/extract` — AI extraction
- `POST /requests` — Create request
- `GET /requests` — List requests
- `GET /requests/{id}` — Get request
- `PATCH /requests/{id}` — Update request
- `POST /requests/{id}/confirm` — Confirm
- `POST /requests/{id}/cancel` — Cancel

### Kits
- `GET /kits/templates` — Kit templates
- `POST /kits/calculate` — Calculate feasibility

### Allocations
- `POST /allocations/generate` — Generate plan
- `GET /allocations` — List plans
- `GET /allocations/{id}` — Get plan
- `POST /allocations/{id}/approve` — Atomic approve
- `POST /allocations/{id}/reject` — Reject
- `POST /allocations/{id}/explain` — AI explanation

### Assignments
- `GET /assignments` — List assignments
- `POST /assignments/{id}/claim` — Claim (volunteer)
- `POST /assignments/{id}/pickup` — Pickup
- `POST /assignments/{id}/deliver` — Deliver
- `POST /assignments/{id}/confirm` — Confirm receipt
- `POST /assignments/{id}/cancel` — Cancel
- `POST /assignments/{id}/report-disruption` — Report issue

### Weather
- `GET /weather/{location}` — Get forecast
- `POST /weather/refresh` — Refresh all
- `POST /weather/simulate` — Simulate scenario

### Replanning
- `POST /replanning/generate` — Generate proposal
- `GET /replanning` — List proposals
- `POST /replanning/{id}/approve` — Approve
- `POST /replanning/{id}/reject` — Reject

### Knowledge
- `GET /knowledge/documents` — List documents
- `POST /knowledge/search` — RAG search

### AI
- `POST /ai/orchestrate` — Agent orchestration
- `POST /ai/explain` — Explain allocation

### Analytics
- `GET /analytics/overview` — Overview metrics
- `GET /analytics/fulfilment` — Fulfilment data
- `POST /analytics/benchmark` — Run benchmark
