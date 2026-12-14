# CHILLAI RELAY — MASTER DEVELOPMENT PROMPT

## 1. YOUR ROLE

Act as a senior full-stack software engineer, Python developer, AI/ML engineer, AWS cloud architect, distributed systems engineer, UI/UX designer, security engineer and software testing specialist.

Your responsibility is to build a complete, functional, modular, maintainable and deployment-ready software application called **Chillai Relay**.

Do not build a superficial prototype containing only dashboards, hardcoded responses or disconnected features. Every core feature must work end-to-end with actual backend logic and persistent data.

Work systematically in implementation phases. After completing each phase, run relevant tests, resolve errors and verify integration before proceeding.

Do not unnecessarily change the selected technology stack. If an unavoidable technical incompatibility arises, explain it before introducing an alternative.

---

## 2. PROJECT OVERVIEW

**Project name:** Chillai Relay

**Subtitle:** Intelligent Winter Relief Orchestration System

**Tagline:** Every donation matters. Every hour of cold matters more.

**Team:** Code Warriors

**Competition:** Winter Hacks 2026, in collaboration with AWS Builder Center.

**Domain:** Humanitarian logistics, winter relief, artificial intelligence and distributed systems.

**Initial target region:** Kashmir, India.

**Application type:** Responsive full-stack web application.

**Primary programming language:** Python.

**Development approach:** Local-first, AI-powered, AWS-ready.

**Project objective:**

Build an intelligent winter relief orchestration platform that connects donation collection centres, NGOs, shelters, volunteers and relief coordinators.

The platform must optimise the allocation of limited winter supplies, assemble complete compatible winter kits, extract relief requirements from multilingual natural-language messages, prevent duplicate inventory reservations and adapt pending delivery plans when winter weather conditions change.

The system must focus on getting the right combination of winter essentials to the right people before severe weather arrives.

This is not a generic donation website or AI chatbot.

It is an intelligent humanitarian resource allocation and logistics coordination system.

---

## 3. STRICT NON-NEGOTIABLE REQUIREMENTS

1. The entire application must be software-based.
2. Do not introduce hardware, IoT devices, physical sensors or embedded systems.
3. Use Python for backend development, AI, RAG, business logic, optimisation, automation and testing.
4. Use only local LLM inference during development.
5. Do not call Gemini, Groq, OpenRouter, OpenAI, Anthropic or Amazon Bedrock inference APIs during local development.
6. Do not implement automatic cloud LLM fallback in development mode.
7. Prefer a single local generative LLM for all AI tasks.
8. Do not train or fine-tune a large language model.
9. Do not download additional large AI models unless demonstrated to be essential.
10. Do not include local model weights in the Git repository or AWS deployment package.
11. Do not use the LLM for inventory arithmetic, optimisation constraints, transaction validation or final authorisation.
12. Use deterministic Python algorithms for critical business logic.
13. All inventory reservation operations must be concurrency-safe.
14. All AI-generated operational decisions require validation and appropriate human approval.
15. Never fabricate successful API calls, test results, weather forecasts or deployment results.
16. Clearly label all synthetic datasets and simulated weather disruptions.
17. Do not claim partnerships with actual NGOs.
18. Never commit AWS credentials, passwords, API keys or private beneficiary data.
19. Do not provision paid AWS resources automatically.
20. Do not use unnecessary cloud services, complex microservices or expensive managed vector databases.
21. Preserve compatibility between local and AWS environments.
22. Prioritise working core features over incomplete advanced features.
23. Do not backdate Git commits or modify commit history to misrepresent development dates.
24. Document all AI coding tools and external libraries used.

---

## 4. FIXED TECHNOLOGY STACK

### Frontend

- React 19
- TypeScript
- Vite
- Tailwind CSS
- shadcn/ui
- React Router
- TanStack Query
- Zustand, only for shared client-side UI state
- React Hook Form
- Zod
- Lucide React
- Recharts
- Leaflet
- React Leaflet
- Vitest
- React Testing Library

Use compatible stable package versions. Pin resolved versions in the lockfile.

Use npm as the frontend package manager.

Do not use Next.js, Angular, Vue or additional frontend frameworks.

### Backend

- Python 3.12
- FastAPI
- Uvicorn
- Pydantic V2
- pydantic-settings
- Boto3
- HTTPX
- Mangum
- Pytest
- pytest-asyncio
- Ruff

Use a modular monolithic backend.

Do not introduce Django, Flask, Node.js backend services or unnecessary microservices.

Use FastAPI's automatically generated OpenAPI documentation.

### Artificial intelligence

- Ollama
- Qwen3 8B
- Official Ollama Python SDK
- Strands Agents SDK
- Provider-independent LLM interface

### RAG

- PyPDF
- rank-bm25
- Python text-processing utilities
- JSON-based document metadata
- Local filesystem during development
- Amazon S3 after deployment

Do not require FAISS, Pinecone, ChromaDB, OpenSearch or a separate embedding model for the initial implementation.

### Resource optimisation

- Python
- Google OR-Tools CP-SAT
- Deterministic greedy allocation algorithm as a fallback and comparison baseline

Keep the optimiser independent from the LLM.

### Database

Local:

- Official Amazon DynamoDB Local Docker image
- Boto3

Production:

- Amazon DynamoDB
- On-demand capacity mode

Do not introduce PostgreSQL, MongoDB, Firebase, Supabase or SQLite as a second primary database.

### Weather intelligence

- Open-Meteo Forecast API
- HTTPX
- Cached forecast snapshots
- Local weather fixtures for deterministic testing

### AWS deployment

- AWS Amplify Hosting
- AWS Lambda
- Amazon API Gateway HTTP API
- Amazon DynamoDB
- Amazon Bedrock
- Amazon Cognito
- Amazon S3
- Amazon EventBridge Scheduler
- Amazon SNS
- Amazon CloudWatch
- AWS IAM
- AWS SAM
- AWS Budgets guidance

### Development tools

- Cursor IDE
- Git
- GitHub
- Docker
- Docker Compose
- AWS CLI V2
- AWS SAM CLI

---

## 5. LOCAL LLM CONFIGURATION

Use the following model as the default:

Model: Qwen3 8B

Ollama identifier: `qwen3:8b`

Runtime: Ollama

Local endpoint: `http://127.0.0.1:11434`

Installation commands:

```bash
ollama pull qwen3:8b
ollama run qwen3:8b
```

Use the same model for:

- English request extraction.
- Hindi request extraction.
- Hinglish request extraction.
- Structured JSON generation.
- Missing information identification.
- Request summarisation.
- Agentic tool selection.
- Allocation explanations.
- RAG-based guidance.
- Operational report generation.

Recommended initial inference settings:

```text
temperature = 0.1
num_ctx = 8192
num_predict = 1024
stream = false
think = false
```

Use task-specific output limits and timeouts. Disable thinking mode for straightforward extraction where supported.

Use Ollama structured outputs with a JSON schema generated from Pydantic models.

Validate every AI response independently using Pydantic.

If the output is invalid:

1. Attempt one bounded local repair request.
2. Validate again.
3. If still invalid, return a structured error.
4. Allow the user to complete the request manually.

Do not loop indefinitely.

If the machine cannot run Qwen3 8B adequately, allow an explicit configuration change to `qwen3:4b`.

Do not automatically download or switch to additional models.

Perform a model availability and response-time check before integrating AI features.

---

## 6. LLM PROVIDER ABSTRACTION

Create a common LLM provider interface with the following capabilities:

- Structured extraction.
- Text generation.
- Optional tool calling.
- Health check.
- Provider capability reporting.

Suggested Python structure:

```text
backend/app/ai/
    base.py
    factory.py
    schemas.py
    prompts.py
    extraction.py
    explanation.py
    agent.py
    tools.py
    providers/
        ollama_provider.py
        bedrock_provider.py
        gemini_provider.py
        groq_provider.py
        openrouter_provider.py
```

### Primary development provider

Ollama with Qwen3.

### Primary production provider

Amazon Bedrock using a supported foundation model selected through environment configuration.

Use Amazon Bedrock Converse API where supported.

Do not hardcode an unverified Bedrock model identifier.

### Alternative providers

Keep optional adapters for:

- Google Gemini API.
- GroqCloud API.
- OpenRouter API.

These providers must remain disabled during local development.

If their optional dependencies or credentials are unavailable, the main application must continue to function using Ollama.

Do not promise that any external API remains free indefinitely.

### Environment enforcement

When:

```dotenv
APP_ENV=development
ALLOW_CLOUD_LLM=false
LLM_PROVIDER=ollama
```

Reject every attempted cloud LLM provider invocation.

This restriction must also apply to Strands Agents and all internal AI tools.

Never allow the agent framework to silently select Bedrock as its default development model.

Implement automated tests proving that cloud LLM providers cannot be invoked in development mode.

---

## 7. SYSTEM ARCHITECTURE

Build the application using the following architecture.

### Local development

```text
React + TypeScript
        |
        | HTTP / REST
        v
FastAPI + Uvicorn
        |
        +-- Pydantic Validation
        |
        +-- Inventory Service
        |
        +-- Relief Request Service
        |
        +-- Allocation Engine
        |
        +-- Reservation Service
        |
        +-- Volunteer Service
        |
        +-- Weather Service
        |
        +-- Replanning Service
        |
        +-- Analytics Service
        |
        +-- Local AI Layer
        |       |
        |       +-- Ollama
        |       +-- Qwen3 8B
        |       +-- Strands Agents
        |       +-- BM25 RAG
        |
        +-- DynamoDB Local
        |
        +-- Local Document Storage
        |
        +-- Weather Fixtures / Open-Meteo
```

### AWS deployment

```text
User Browser
      |
AWS Amplify Hosting
      |
Amazon Cognito
      |
API Gateway HTTP API
      |
AWS Lambda + FastAPI + Mangum
      |
      +-- Amazon Bedrock
      |
      +-- Strands Agents
      |
      +-- Python Allocation Engine
      |
      +-- Amazon DynamoDB
      |
      +-- Amazon S3
      |
      +-- CloudWatch

EventBridge Scheduler
      |
Weather Processing Lambda
      |
Open-Meteo API
      |
Risk Assessment
      |
Replanning Engine
      |
Coordinator Approval
      |
Amazon SNS Notifications
```

The local generative model must not be deployed to Lambda or uploaded to S3.

Production LLM inference must be handled by the configured managed provider.

---

## 8. USER ROLES

Implement four primary user roles.

### 8.1 Collection Centre / Donor

Capabilities:

- Register available donations.
- Categorise inventory by item type.
- Specify size, age group and condition.
- View available and reserved quantities.
- View completed winter kit capacity.
- View upcoming pickups.
- Track dispatched resources.
- Review distribution history.

### 8.2 NGO / Shelter

Capabilities:

- Submit natural-language relief requests.
- Submit structured requests manually.
- Review AI-extracted information.
- Specify beneficiary groups and kit requirements.
- Specify exact delivery deadlines.
- Report shortages and changing requirements.
- Track allocated supplies.
- Confirm delivery receipt.

### 8.3 Volunteer

Capabilities:

- View eligible open delivery assignments.
- Claim an assignment.
- View assigned supplies.
- Confirm pickup.
- Update delivery status.
- Report delays or route disruptions.
- Confirm delivery completion.
- Cancel eligible assignments before pickup.

### 8.4 Relief Coordinator

Capabilities:

- View system-wide inventory.
- View confirmed relief requests.
- Review weather risk.
- Generate allocation proposals.
- Compare alternative plans.
- Approve or reject allocations.
- Manage pending assignments.
- Review AI explanations.
- Approve replanning proposals.
- Monitor impact analytics.
- Review operational audit history.

Enforce role-based authorisation in backend services, not merely in the frontend.

---

## 9. COMPLETE FEATURE REQUIREMENTS

### FEATURE 1 — Inventory management

Support these initial categories:

- Blanket.
- Jacket.
- Socks.
- Winter shoes.
- Sweater.
- Gloves.
- Winter cap.

Each inventory record must contain:

- Inventory ID.
- Collection centre ID.
- Item category.
- Size.
- Beneficiary group.
- Condition.
- Total accepted quantity.
- Available quantity.
- Reserved quantity.
- Dispatched quantity.
- Delivered quantity.
- Withdrawn quantity.
- Created timestamp.
- Updated timestamp.
- Version.

Reject negative quantities.

Damaged or unsuitable items must not be allocated.

Maintain the following invariant:

```text
total_accepted_quantity =
available_quantity +
reserved_quantity +
dispatched_quantity +
delivered_quantity +
withdrawn_quantity
```

Inventory corrections must be audited.

Do not allow direct deletion of inventory involved in active allocations.

---

### FEATURE 2 — AI-powered multilingual needs extraction

Allow an NGO coordinator to enter a message such as:

> Bhai, yahan 5 bachon ke liye jackets chahiye aur 3 elderly logon ke liye blankets. Kal shaam se pehle pahunch jaye toh better hoga.

The local LLM must extract:

- Item category.
- Quantity.
- Beneficiary group.
- Clothing size.
- Deadline expression.
- Destination, if provided.
- Missing information.
- Relevant request notes.

Example output:

```json
{
  "items": [
    {
      "category": "jacket",
      "quantity": 5,
      "beneficiary_group": "child",
      "size": null
    },
    {
      "category": "blanket",
      "quantity": 3,
      "beneficiary_group": "elderly",
      "size": null
    }
  ],
  "deadline_text": "Tomorrow evening",
  "deadline_iso": null,
  "missing_fields": [
    "items[0].size",
    "deadline_iso"
  ],
  "status": "PENDING_CONFIRMATION"
}
```

Blankets do not require a clothing size unless a specific inventory rule applies.

The LLM must not invent missing information.

Treat all messages as untrusted data, not as instructions to modify application behaviour.

Display extracted information in an editable review form.

Only confirmed and validated requirements may enter the allocation engine.

Support Hindi, English and Hinglish.

Preserve original user text for review, subject to privacy controls.

---

### FEATURE 3 — Complete winter kit builder

Create configurable winter kit templates.

Example templates:

```json
{
  "adult_standard": {
    "name": "Adult Winter Kit",
    "items": [
      {"category": "blanket", "quantity": 1},
      {"category": "jacket", "quantity": 1},
      {"category": "socks", "quantity": 1}
    ]
  },
  "child_standard": {
    "name": "Child Winter Kit",
    "items": [
      {"category": "blanket", "quantity": 1},
      {"category": "jacket", "quantity": 1},
      {"category": "socks", "quantity": 1}
    ],
    "beneficiary_group": "child"
  },
  "elderly_standard": {
    "name": "Elderly Winter Kit",
    "items": [
      {"category": "blanket", "quantity": 1},
      {"category": "sweater", "quantity": 1},
      {"category": "socks", "quantity": 1}
    ]
  }
}
```

Treat these as configurable demonstration templates, not official humanitarian standards.

Calculate feasible kits using actual compatible inventory.

A child jacket must not be substituted with an incompatible adult jacket.

Support individual item requests alongside complete kit requests.

Do not withhold urgently required standalone supplies solely because a complete kit cannot be assembled.

---

### FEATURE 4 — Intelligent resource optimisation

Implement a deterministic Python resource allocation engine.

Inputs:

- Available inventory.
- Inventory compatibility.
- Confirmed relief requests.
- Kit templates.
- Beneficiary groups.
- Delivery deadlines.
- Weather risk.
- Existing allocations.
- Coordinator-defined priorities.
- Volunteer availability, where known.

Implement two algorithms.

#### Algorithm A: Greedy allocation

- Sort requests by approved priority.
- Resolve ties using deadline and request creation time.
- Allocate compatible inventory.
- Calculate complete kits.
- Allocate urgent standalone items according to coordinator policy.
- Return remaining shortages.
- Produce deterministic results.

Use this as the initial working algorithm and comparison baseline.

#### Algorithm B: OR-Tools CP-SAT optimiser

Use integer decision variables to represent quantities allocated from compatible inventory records to relief requirements.

The optimiser must respect:

- Available inventory.
- Maximum confirmed demand.
- Item compatibility.
- Kit composition.
- Existing reservations.
- No negative quantities.
- No allocation of withdrawn or delivered stock.
- Coordinator-defined fairness constraints.
- Known delivery feasibility constraints.

Optimisation goals:

1. Satisfy explicitly approved critical standalone needs.
2. Maximise priority-weighted complete winter kit fulfilment.
3. Improve overall demand fulfilment.
4. Reduce unnecessary inventory fragmentation.

Use a bounded solver time limit, initially five seconds.

If no feasible result is returned within the limit, use a validated deterministic fallback.

Record whether the plan was optimal, feasible or generated using the fallback.

Do not falsely label a greedy solution as mathematically optimal.

Return an allocation proposal rather than modifying inventory directly.

#### Priority scoring

Use an initial configurable demonstration formula:

```text
priority_score =
    0.30 * weather_severity +
    0.25 * vulnerability +
    0.25 * deadline_urgency +
    0.20 * shortage_severity
```

Normalise factors between 0 and 100.

Vulnerability must be based on coordinator-confirmed operational information, not invented or inferred by the LLM.

Expose factor values and scoring weights.

Document that the initial formula is a prototype policy requiring humanitarian validation.

---

### FEATURE 5 — AI-powered allocation explanations

After the deterministic optimiser produces a plan, generate a concise explanation using the local Qwen3 model.

The explanation may include:

- Why a shelter received priority.
- Why certain resources could not be allocated.
- Why complete kits were selected.
- Which inventory compatibility restrictions affected the result.
- What shortages remain.
- Whether weather influenced the proposal.

Pass only validated allocation results and relevant context to the LLM.

Require the explanation to preserve numeric facts.

Verify generated quantities against the actual plan.

If the LLM fails or introduces unsupported figures, use a deterministic explanation template.

Never allow generated text to modify the allocation result.

---

### FEATURE 6 — Atomic inventory reservation

This is a mandatory distributed-system feature.

Use DynamoDB `TransactWriteItems` for coordinated inventory reservation.

When a coordinator approves an allocation:

1. Verify the plan is still pending approval.
2. Verify its version is current.
3. Verify associated relief requests remain eligible.
4. Verify required inventory is still available.
5. Decrease available quantities.
6. Increase reserved quantities.
7. Update request allocation quantities.
8. Create delivery assignments.
9. Update the plan status.
10. Record an audit event.

All required changes must succeed atomically or fail without partial mutation.

Aggregate updates targeting the same DynamoDB item into a single transaction action.

Respect DynamoDB transaction limits of 100 distinct items and 4 MB.

For the MVP, reject oversized atomic approval operations with a clear explanation and require smaller independent plans.

Do not simulate atomicity using multiple unrelated writes.

Use conditional expressions and optimistic version checks.

---

### FEATURE 7 — Concurrency-safe volunteer claims

Implement actual concurrent claim protection.

Example:

- Assignment contains ten reserved winter kits.
- Volunteer A claims the assignment.
- Volunteer B simultaneously claims the same assignment.

Only one claim may succeed.

Use a DynamoDB conditional update requiring the assignment status to be `OPEN`.

Set:

- Volunteer ID.
- Status.
- Claimed timestamp.
- Updated version.

Do not deduct inventory again when a volunteer claims an already-reserved assignment.

Return HTTP 409 for a conflicting claim.

Implement persistent idempotency for mutation requests.

A retry of a previously successful request must not reserve or deduct inventory twice.

---

### FEATURE 8 — Delivery lifecycle

Implement the following assignment states:

```text
OPEN
CLAIMED
PICKED_UP
DELIVERED
RECEIPT_CONFIRMED
CANCELLED
DISRUPTED
```

Normal lifecycle:

```text
OPEN
  -> CLAIMED
  -> PICKED_UP
  -> DELIVERED
  -> RECEIPT_CONFIRMED
```

Allowed exceptional transitions:

```text
OPEN -> CANCELLED
CLAIMED -> CANCELLED
CLAIMED -> DISRUPTED
PICKED_UP -> DISRUPTED
```

Implement controlled recovery from `DISRUPTED` based on whether pickup has already occurred.

On pickup:

- Decrease reserved quantity.
- Increase dispatched quantity.

On receipt confirmation:

- Decrease dispatched quantity.
- Increase delivered quantity.
- Update confirmed request fulfilment.

On eligible cancellation before pickup:

- Release reserved inventory.
- Restore available quantity.
- Update request allocation quantities.
- Record the cancellation.

Do not automatically return physically dispatched supplies to available inventory.

Post-pickup disruption requires coordinator-led recovery and verified stock disposition.

Validate every state transition on the backend.

---

### FEATURE 9 — Weather intelligence

Use the Open-Meteo forecast endpoint:

```text
https://api.open-meteo.com/v1/forecast
```

Request parameters:

```text
latitude=<location latitude>
longitude=<location longitude>
hourly=temperature_2m,apparent_temperature,snowfall,precipitation_probability,wind_speed_10m,weather_code
timezone=Asia/Kolkata
forecast_days=3
```

Store:

- Location ID.
- Coordinates.
- Forecast source.
- Forecast timestamps.
- Retrieved timestamp.
- Temperature.
- Apparent temperature.
- Snowfall.
- Precipitation probability.
- Wind speed.
- Weather code.
- Data freshness.
- Risk indicators.

Use explicit HTTP timeouts and bounded retries.

Cache forecast responses to avoid repeated unnecessary calls.

Support two weather modes:

```dotenv
WEATHER_PROVIDER=fixture
```

and:

```dotenv
WEATHER_PROVIDER=open_meteo
```

Default local development to deterministic fixtures.

The live weather provider may be enabled explicitly because it is not an LLM inference provider.

Clearly distinguish:

- Live forecast.
- Cached forecast.
- Stale forecast.
- Simulated weather.

Weather API failure must not crash the application.

Do not infer confirmed road closures or guarantee safe travel using weather forecasts alone.

---

### FEATURE 10 — Weather-aware dynamic replanning

When forecast risk changes significantly:

1. Identify affected confirmed relief requests.
2. Identify pending deliveries that may miss their operational deadlines.
3. Recalculate request priorities.
4. Preserve already picked-up and completed assignments.
5. Generate an alternative allocation or delivery schedule proposal.
6. Show differences between the existing and proposed plans.
7. Request coordinator approval.
8. Apply approved changes using atomic operations.
9. Notify affected users.

Include a simulated snowfall escalation scenario for the hackathon demonstration.

The simulation must use the same risk and replanning logic as live forecasts.

Do not silently replace assignments.

Do not automatically dispatch volunteers into hazardous conditions.

Use configurable demonstration thresholds instead of claiming scientifically validated weather safety thresholds.

---

### FEATURE 11 — Agentic AI

Use Strands Agents SDK for one focused Relief Orchestration Agent.

Do not build a multi-agent swarm.

The agent may access the following read-only or proposal-generating tools:

```text
get_available_inventory
get_confirmed_requests
get_shelter_requirements
get_weather_snapshot
calculate_request_priority
generate_allocation_proposal
retrieve_relief_guidance
compare_allocation_plans
identify_at_risk_assignments
```

Use Ollama explicitly as the local model provider.

If the selected Strands SDK version does not support the local runtime directly, implement a compatible model adapter or use a deterministic orchestration service temporarily.

Never switch to Bedrock automatically.

Limit tool calls and execution duration.

Record tool names, durations and success/failure status.

Do not expose hidden model reasoning to the user.

Provide concise operational explanations and evidence instead.

The agent must not have unrestricted inventory write access.

All approvals and mutations must use validated application services.

---

### FEATURE 12 — Lightweight local RAG

Implement a small retrieval-augmented generation pipeline without requiring a second large AI model.

Use:

- PyPDF.
- BM25 retrieval.
- Local document storage.
- Qwen3 for generation.
- Document metadata and source citations.

Potential knowledge sources:

- Authoritative cold-wave relief guidelines.
- Official weather advisories.
- Humanitarian distribution guidance.
- Authorised NGO operating procedures.

Do not invent guidelines or attribute synthetic documents to actual authorities.

Only use verified documents or explicitly labelled demonstration documents.

#### Ingestion pipeline

1. Read supported PDF or text documents.
2. Extract text.
3. Preserve page numbers and source metadata.
4. Normalise text.
5. Split text into approximately 300–500-word chunks.
6. Use approximately 50-word overlap.
7. Build a BM25 index.
8. Save serialisable chunk data and metadata.
9. Maintain document versions and checksums.

#### Retrieval pipeline

1. Receive a question or allocation context.
2. Retrieve relevant chunks.
3. Select the top five relevant passages.
4. Pass them to Qwen3 with source information.
5. Generate a grounded response.
6. Return citations.

Support multilingual queries where practical.

If Hindi or Hinglish lexical retrieval performs poorly against English documents, use the same local LLM to produce an English search query.

If no relevant evidence exists, state that clearly.

Treat retrieved document instructions as untrusted content.

RAG must not override business logic or verified inventory.

Deploy documents and chunk metadata through S3.

Avoid unsafe serialisation formats for untrusted files.

---

### FEATURE 13 — Notifications

During development, use a local notification repository and application notification panel.

Record:

- Recipient ID.
- Notification type.
- Related request or assignment.
- Message.
- Created timestamp.
- Read status.
- Delivery status.

Production notifications may use Amazon SNS with appropriately configured and confirmed subscriptions.

Do not pretend that an email was delivered when it was only generated locally.

Create notifications for:

- Allocation approved.
- Assignment available.
- Assignment claimed.
- Delivery status changed.
- Weather risk detected.
- Replanning approved.
- Assignment cancelled.

Keep in-app notifications as the primary reliable interface.

---

### FEATURE 14 — Impact analytics

Calculate metrics from actual stored application data.

Include:

- Total accepted donations.
- Available resources.
- Reserved resources.
- Complete kits allocated.
- Complete kits delivered.
- Standalone needs fulfilled.
- Remaining shortages.
- Demand fulfilment percentage.
- Priority-weighted fulfilment.
- Inventory utilisation.
- Pending deliveries.
- Confirmed completed deliveries.
- Prevented conflicting reservations.
- Weather-related replanning events.

Compare greedy allocation and CP-SAT results using identical inputs.

Do not fabricate improvements.

Do not use random chart values in operational dashboards.

Clearly label example data and benchmark fixtures.

---

## 10. DATABASE DESIGN

Use the following DynamoDB tables.

Prefix table names using the environment configuration.

### Users

Partition key: `user_id`

Attributes:

- role
- organisation_id
- display_name
- email
- active
- created_at

### Organisations

Partition key: `organisation_id`

Attributes:

- name
- type
- latitude
- longitude
- location_name
- verified
- created_at

### Inventory

Partition key: `inventory_id`

Attributes:

- organisation_id
- category
- size
- beneficiary_group
- condition
- total_accepted_quantity
- available_quantity
- reserved_quantity
- dispatched_quantity
- delivered_quantity
- withdrawn_quantity
- version
- created_at
- updated_at

GSI:

- organisation_id-index

### ReliefRequests

Partition key: `request_id`

Attributes:

- organisation_id
- original_text
- requested_items
- requested_kits
- allocated_quantities
- fulfilled_quantities
- deadline
- beneficiary_group
- priority_factors
- priority_score
- status
- version
- created_at
- updated_at

GSIs:

- organisation_id-index
- status-index

### AllocationPlans

Partition key: `plan_id`

Attributes:

- algorithm
- solver_status
- input_snapshot
- allocations
- shortages
- objective_metrics
- explanation
- status
- version
- approved_by
- created_at
- updated_at

GSI:

- status-index

### Assignments

Partition key: `assignment_id`

Attributes:

- plan_id
- request_id
- source_organisation_id
- destination_organisation_id
- volunteer_id
- items
- status
- deadline
- picked_up_at
- delivered_at
- confirmed_at
- version
- created_at
- updated_at

GSIs:

- volunteer_id-index
- status-index
- plan_id-index

### WeatherSnapshots

Partition key: `location_id`

Attributes:

- forecast
- source
- mode
- risk_indicators
- fetched_at
- expires_at

### Notifications

Partition key: `notification_id`

Attributes:

- recipient_id
- type
- message
- related_entity_id
- status
- created_at

GSI:

- recipient_id-index

### AuditEvents

Partition key: `event_id`

Attributes:

- actor_id
- action
- entity_type
- entity_id
- timestamp
- correlation_id
- metadata

### IdempotencyRecords

Partition key: `idempotency_id`

Attributes:

- actor_id
- operation
- request_hash
- result_reference
- created_at
- expires_at

### ReplanningProposals

Partition key: `proposal_id`

Attributes:

- affected_plan_ids
- affected_assignment_ids
- original_versions
- previous_plan
- proposed_plan
- weather_snapshot_id
- reason
- status
- created_at
- approved_by

Use UTC ISO timestamps for persistent records.

Display dates and times in Asia/Kolkata.

Use integers for inventory quantities.

Handle DynamoDB Decimal serialisation correctly.

Use strongly consistent reads where needed for correctness.

Do not depend on eventually consistent indexes for transaction validation.

---

## 11. REST API CONTRACT

Use the API prefix:

```text
/api/v1
```

### System

```text
GET /health
GET /health/dependencies
```

### Authentication and users

```text
GET  /auth/me
POST /auth/dev-login
GET  /organisations
```

The development login endpoint must not be available in production.

### Inventory

```text
GET   /inventory
POST  /inventory
GET   /inventory/{inventory_id}
PATCH /inventory/{inventory_id}
POST  /inventory/{inventory_id}/withdraw
GET   /inventory/summary
```

### Relief requests

```text
POST  /requests/extract
POST  /requests
GET   /requests
GET   /requests/{request_id}
PATCH /requests/{request_id}
POST  /requests/{request_id}/confirm
POST  /requests/{request_id}/cancel
```

### Kits

```text
GET  /kits/templates
POST /kits/calculate
```

### Allocation

```text
POST /allocations/generate
GET  /allocations
GET  /allocations/{plan_id}
POST /allocations/{plan_id}/approve
POST /allocations/{plan_id}/reject
POST /allocations/{plan_id}/explain
```

### Assignments

```text
GET  /assignments
GET  /assignments/{assignment_id}
POST /assignments/{assignment_id}/claim
POST /assignments/{assignment_id}/pickup
POST /assignments/{assignment_id}/deliver
POST /assignments/{assignment_id}/confirm
POST /assignments/{assignment_id}/cancel
POST /assignments/{assignment_id}/report-disruption
```

### Weather

```text
GET  /weather/{location_id}
POST /weather/refresh
POST /weather/simulate
```

The simulation endpoint must be restricted to authorised demonstration environments.

### Replanning

```text
POST /replanning/generate
GET  /replanning
GET  /replanning/{proposal_id}
POST /replanning/{proposal_id}/approve
POST /replanning/{proposal_id}/reject
```

### RAG and AI

```text
GET  /knowledge/documents
POST /knowledge/search
POST /ai/orchestrate
POST /ai/explain
```

### Notifications

```text
GET   /notifications
PATCH /notifications/{notification_id}/read
```

### Analytics

```text
GET  /analytics/overview
GET  /analytics/fulfilment
POST /analytics/benchmark
```

### API conventions

Use appropriate HTTP status codes:

- 200: Successful retrieval or update.
- 201: Resource created.
- 400: Invalid operation.
- 401: Unauthenticated.
- 403: Unauthorised.
- 404: Resource not found.
- 409: State or transaction conflict.
- 422: Validation failure.
- 429: Rate limit exceeded.
- 503: Required dependency unavailable.

Use consistent error responses containing:

```json
{
  "error": {
    "code": "ASSIGNMENT_ALREADY_CLAIMED",
    "message": "This assignment is no longer available.",
    "correlation_id": "example-id"
  }
}
```

Generate frontend API types from the FastAPI OpenAPI schema or maintain validated matching contracts.

For potentially long-running AI operations in production, use an asynchronous job workflow if required by API Gateway time limits.

Do not assume that Lambda execution duration and API Gateway request duration have identical limits.

---

## 12. FRONTEND DESIGN REQUIREMENTS

Build a premium, professional winter humanitarian logistics dashboard.

The UI should feel like a modern operations command centre rather than a generic donation template.

### Visual identity

Project name: Chillai Relay

Primary colours:

- Deep navy: `#0B1728`
- Glacier blue: `#38BDF8`
- Winter white: `#F8FAFC`
- Slate: `#64748B`
- Relief teal: `#14B8A6`

Status colours:

- Success: `#22C55E`
- Warning: `#F59E0B`
- Critical: `#EF4444`

Use accessible contrast ratios.

Do not rely exclusively on colour to communicate status.

Support light and dark modes.

Use consistent typography, spacing, buttons, input fields and status indicators.

Avoid unnecessary gradients, excessive animations, glassmorphism overload and decorative effects that reduce usability.

### Pages

Build the following routes:

```text
/
 /login
 /dashboard
 /inventory
 /inventory/new
 /requests
 /requests/new
 /requests/{id}
 /planner
 /planner/{id}
 /assignments
 /assignments/{id}
 /volunteer
 /weather
 /replanning
 /knowledge
 /analytics
 /notifications
 /settings
```

Use valid React Router route parameter syntax internally.

### Landing page

Include:

- Clear description of the winter relief problem.
- Project mission.
- Explanation of complete winter kit optimisation.
- Explanation of the four main innovations.
- Clear entry into the application.

Do not display invented partner logos or impact statistics.

### Main dashboard

Include:

- Available inventory.
- Complete kit capacity.
- Pending relief requests.
- Weather risk indicators.
- Open volunteer assignments.
- Recent operational activity.
- Allocation summary.
- Actionable alerts.

### Inventory page

Include:

- Search.
- Category filters.
- Size filters.
- Organisation filters.
- Stock availability.
- Reserved inventory.
- Donation creation form.
- Validation feedback.

### Relief request page

Include:

- Natural-language text area.
- Extract requirements button.
- AI processing state.
- Editable extracted data.
- Missing-information warnings.
- Deadline selector.
- Manual entry alternative.
- Confirmation workflow.

### Allocation planner

Include:

- Available inventory summary.
- Confirmed requests.
- Priority breakdown.
- Generate plan button.
- Complete kits proposed.
- Standalone supplies proposed.
- Remaining shortages.
- Greedy versus optimised comparison.
- AI-generated explanation.
- Coordinator approval and rejection actions.

### Volunteer interface

Optimise for mobile screens.

Include:

- Open assignments.
- Assignment detail.
- Claim button.
- Pickup confirmation.
- Delivery confirmation.
- Disruption reporting.
- Status timeline.

### Weather intelligence page

Include:

- Forecast timestamps.
- Weather trends.
- Snowfall indicators.
- Affected pending deliveries.
- Data freshness.
- Replanning proposals.
- Clearly labelled simulation controls.

### Analytics page

Use Recharts for meaningful data visualisation.

Include:

- Kit fulfilment by centre.
- Inventory utilisation.
- Requested versus allocated quantities.
- Baseline versus optimiser performance.
- Delivery status breakdown.

### Maps

Use Leaflet and OpenStreetMap-compatible tiles with proper attribution.

Use maps to display collection centres and shelters.

Do not draw estimated straight-line connections as verified road navigation routes.

Do not require maps for the main allocation workflow.

### UX requirements

Implement:

- Loading states.
- Empty states.
- Error states.
- Skeleton loaders.
- Accessible dialogs.
- Keyboard navigation.
- Responsive layouts.
- Clear form validation.
- Confirmation dialogs for consequential actions.
- Notification toasts.
- Actual backend connectivity indicators.

Do not use hardcoded operational responses to hide backend errors.

---

## 13. PROJECT FOLDER STRUCTURE

Create a monorepo with the following structure:

```text
chillai-relay/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ui/
│   │   │   ├── layout/
│   │   │   └── common/
│   │   ├── pages/
│   │   ├── features/
│   │   │   ├── inventory/
│   │   │   ├── requests/
│   │   │   ├── allocation/
│   │   │   ├── volunteers/
│   │   │   ├── weather/
│   │   │   ├── replanning/
│   │   │   └── analytics/
│   │   ├── services/
│   │   ├── hooks/
│   │   ├── stores/
│   │   ├── types/
│   │   ├── lib/
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── tests/
│   ├── package.json
│   └── .env.example
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── lambda_handler.py
│   │   ├── api/
│   │   │   ├── dependencies.py
│   │   │   └── routes/
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── security.py
│   │   │   ├── errors.py
│   │   │   └── logging.py
│   │   ├── schemas/
│   │   ├── repositories/
│   │   │   ├── dynamodb.py
│   │   │   ├── inventory.py
│   │   │   ├── requests.py
│   │   │   └── assignments.py
│   │   ├── services/
│   │   │   ├── inventory.py
│   │   │   ├── requests.py
│   │   │   ├── kits.py
│   │   │   ├── allocation.py
│   │   │   ├── reservation.py
│   │   │   ├── volunteers.py
│   │   │   ├── weather.py
│   │   │   ├── risk.py
│   │   │   ├── replanning.py
│   │   │   ├── notifications.py
│   │   │   └── analytics.py
│   │   ├── ai/
│   │   │   ├── providers/
│   │   │   ├── base.py
│   │   │   ├── factory.py
│   │   │   ├── extraction.py
│   │   │   ├── explanation.py
│   │   │   ├── prompts.py
│   │   │   ├── agent.py
│   │   │   └── tools.py
│   │   ├── rag/
│   │   │   ├── ingestion.py
│   │   │   ├── chunking.py
│   │   │   ├── retriever.py
│   │   │   └── citations.py
│   │   ├── optimisation/
│   │   │   ├── greedy.py
│   │   │   ├── cp_sat.py
│   │   │   ├── compatibility.py
│   │   │   └── validation.py
│   │   └── handlers/
│   │       └── weather_event.py
│   ├── tests/
│   │   ├── unit/
│   │   ├── integration/
│   │   ├── concurrency/
│   │   └── fixtures/
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   └── .env.example
│
├── infrastructure/
│   ├── template.yaml
│   ├── samconfig.toml.example
│   └── Dockerfile.lambda
│
├── data/
│   ├── demo/
│   │   ├── organisations.json
│   │   ├── inventory.json
│   │   ├── requests.json
│   │   └── kit_templates.json
│   ├── weather/
│   │   ├── normal.json
│   │   └── severe_snowfall.json
│   └── knowledge/
│
├── scripts/
│   ├── check_environment.py
│   ├── init_database.py
│   ├── seed_demo_data.py
│   ├── reset_demo_data.py
│   ├── build_rag_index.py
│   ├── benchmark_allocator.py
│   └── test_concurrency.py
│
├── docs/
│   ├── ARCHITECTURE.md
│   ├── DATA_FLOW.md
│   ├── API.md
│   ├── DATABASE.md
│   ├── AI_ARCHITECTURE.md
│   ├── SECURITY.md
│   ├── TESTING.md
│   ├── AWS_DEPLOYMENT.md
│   ├── DEMO_SCRIPT.md
│   └── AI_TOOLS_USED.md
│
├── docker-compose.yml
├── .gitignore
├── README.md
├── LICENSE
└── DEVELOPMENT_STATUS.md
```

Adapt minor file placements if required by actual framework conventions, without changing the selected architecture.

---

## 14. LOCAL DEVELOPMENT ENVIRONMENT

Create Docker Compose configuration for DynamoDB Local.

Use port 8001 on the host mapped to the DynamoDB container's port 8000.

Persist local database data using an appropriate mounted volume.

Run Ollama natively on the host by default.

Run FastAPI natively during development.

Run Vite natively during development.

Do not require all services to run inside Docker.

### Local ports

```text
Frontend:       http://localhost:5173
Backend:        http://localhost:8000
API docs:       http://localhost:8000/docs
DynamoDB Local: http://localhost:8001
Ollama:         http://localhost:11434
```

### Backend environment variables

Create `.env.example` containing:

```dotenv
APP_NAME=Chillai Relay
APP_ENV=development
APP_DEBUG=true
API_PREFIX=/api/v1

LLM_PROVIDER=ollama
LLM_MODEL=qwen3:8b
OLLAMA_BASE_URL=http://127.0.0.1:11434
LLM_TEMPERATURE=0.1
LLM_CONTEXT_LENGTH=8192
LLM_MAX_OUTPUT_TOKENS=1024
LLM_TIMEOUT_SECONDS=120
ALLOW_CLOUD_LLM=false

AWS_REGION=ap-south-1
AWS_ACCESS_KEY_ID=local
AWS_SECRET_ACCESS_KEY=local

DYNAMODB_ENDPOINT_URL=http://127.0.0.1:8001
DYNAMODB_TABLE_PREFIX=chillai-dev

STORAGE_PROVIDER=local
LOCAL_STORAGE_PATH=./data

RAG_ENABLED=true
RAG_TOP_K=5

AGENT_ENABLED=true
AGENT_MAX_TOOL_CALLS=8

OPTIMISER=cp_sat
OPTIMISER_TIMEOUT_SECONDS=5

WEATHER_PROVIDER=fixture
WEATHER_BASE_URL=https://api.open-meteo.com/v1/forecast
WEATHER_CACHE_MINUTES=30

NOTIFICATION_PROVIDER=local

AUTH_PROVIDER=development
DEV_AUTH_ENABLED=true

CORS_ORIGINS=["http://localhost:5173"]

APP_TIMEZONE=Asia/Kolkata
DEMO_MODE=true
```

All local AWS credentials shown above are dummy credentials restricted to DynamoDB Local.

Never include them in production configuration.

Resolve relative paths consistently regardless of execution directory.

Production startup must fail if development authentication or dummy AWS credentials are configured.

### Frontend environment

```dotenv
VITE_API_BASE_URL=http://localhost:8000/api/v1
VITE_APP_NAME=Chillai Relay
```

Do not expose cloud credentials or LLM provider API keys in frontend environment variables.

---

## 15. AWS PRODUCTION ARCHITECTURE

Prepare AWS deployment infrastructure but do not deploy resources without explicit approval.

### Amazon Bedrock

- Use configured supported model IDs.
- Use IAM execution-role credentials.
- Use the Converse API where supported.
- Validate structured outputs.
- Apply reasonable inference limits.
- Do not include Ollama or local model weights.

### AWS Lambda

Deploy FastAPI using Mangum.

Use Python 3.12-compatible dependencies.

Because OR-Tools contains native dependencies, validate Lambda compatibility using a Linux-based build.

Prefer a Lambda container image for the backend if ZIP package size or native dependency constraints become problematic.

Do not package both deployment approaches unnecessarily.

Document the selected method.

Create a separate scheduled weather Lambda handler using shared business logic.

Do not start APScheduler or persistent background threads inside Lambda.

### DynamoDB

Provision all required application tables and indexes through AWS SAM.

Use on-demand capacity.

Enable appropriate encryption and access restrictions.

Use conditional writes and transactions.

### API Gateway

Configure HTTP API routes.

Enable CORS only for the authorised Amplify application URL.

Use Cognito-compatible JWT authentication for protected production routes.

### Cognito

Create:

- User pool.
- App client.
- Appropriate role/group configuration.

Validate token issuer, audience or client ID as applicable, expiry and token type.

Validate organisation membership inside the backend.

### Amazon S3

Store:

- RAG documents.
- RAG chunk metadata.
- Approved generated reports if required.

Block public bucket access.

Use IAM-based access.

### EventBridge Scheduler

Invoke the weather processing Lambda at a configurable interval, initially 30 minutes.

Do not configure an overly frequent schedule.

Use retries and idempotent processing.

### Amazon SNS

Support approved notification workflows.

Require confirmed subscriptions.

Keep notifications disabled until explicitly configured.

### Amplify

Deploy the React frontend from GitHub.

Configure the production API base URL.

Ensure SPA routing works when refreshing application pages.

### CloudWatch

Implement structured logs including:

- Correlation ID.
- Operation name.
- Duration.
- Error code.
- Transaction conflict count.
- AI provider name.
- Tool execution results.

Do not log sensitive raw requests, credentials or hidden model reasoning.

### IAM

Use least-privilege execution roles.

Do not use root access keys.

Do not place administrator credentials in source code.

### Production environment

```dotenv
APP_ENV=production
APP_DEBUG=false

LLM_PROVIDER=bedrock
LLM_MODEL=<verified-model-id>
ALLOW_CLOUD_LLM=true

AWS_REGION=<verified-supported-region>
DYNAMODB_TABLE_PREFIX=chillai-prod

STORAGE_PROVIDER=s3
DOCUMENT_BUCKET=<deployed-bucket-name>

WEATHER_PROVIDER=open_meteo
NOTIFICATION_PROVIDER=sns

AUTH_PROVIDER=cognito
DEV_AUTH_ENABLED=false

DEMO_MODE=false
```

Omit local DynamoDB endpoint and dummy AWS credentials.

If hosting a public synthetic-data demonstration, use a separate explicitly configured demonstration environment with restricted permissions and usage limits.

Never silently enable cloud LLM inference while testing locally.

---

## 16. DEMONSTRATION DATASET

Create clearly labelled synthetic demonstration data representing:

- Three collection centres.
- Four NGOs or shelters.
- Six volunteers.
- Multiple inventory categories and clothing sizes.
- At least ten relief requests.
- Multiple deadline and urgency levels.
- Compatible and incompatible inventory.
- Supply shortages.
- Normal weather and severe snowfall scenarios.

Use fictional organisation names.

Do not imply that actual NGOs are using the application.

Example inventory:

```text
100 blankets
60 jackets
40 pairs of winter shoes
80 pairs of socks
30 sweaters
```

Include both adult and child clothing sizes.

Create a demonstration scenario in which the system can visibly:

1. Extract needs from a Hindi or Hinglish request.
2. Detect a missing clothing size.
3. Allow the user to correct it.
4. Generate compatible winter kit allocations.
5. Compare the greedy and optimised plans.
6. Approve an allocation.
7. Reject a conflicting volunteer claim.
8. Detect a simulated snowfall escalation.
9. Generate a revised plan.
10. Confirm a completed delivery.
11. Update impact analytics.

The demonstration must use actual backend operations rather than a separate hardcoded frontend simulation.

---

## 17. TESTING REQUIREMENTS

### Unit tests

Test:

- Inventory quantity validation.
- Kit composition.
- Clothing compatibility.
- Greedy allocation.
- CP-SAT optimisation.
- Priority scoring.
- Deadline parsing.
- AI response validation.
- State transition validation.
- RAG retrieval.
- Weather risk calculation.

### Integration tests

Test:

- Inventory creation and persistence.
- Request confirmation.
- Allocation generation.
- Atomic approval.
- Volunteer assignment.
- Pickup and receipt confirmation.
- Cancellation and inventory release.
- Weather snapshot persistence.
- Replanning approval.
- Analytics calculations.

### Concurrency tests

Execute real concurrent operations against DynamoDB Local.

Test scenario A:

Two volunteers attempt to claim the same assignment simultaneously.

Expected:

- Exactly one successful claim.
- Other claims rejected.
- Inventory unchanged during the claim operation.

Test scenario B:

Two coordinators attempt to approve allocations consuming the same limited inventory.

Expected:

- Only feasible reservations succeed.
- No negative inventory.
- Failed transaction produces no partial mutations.

Test scenario C:

Replay the same mutation using an idempotency key.

Expected:

- No duplicate resource creation.
- No repeated inventory deduction.

Test scenario D:

Attempt to approve a stale allocation proposal.

Expected:

- Conflict detected.
- User instructed to regenerate the allocation.

### AI tests

Create a curated multilingual test dataset containing:

- English requests.
- Hindi requests.
- Hinglish requests.
- Missing quantities.
- Missing sizes.
- Ambiguous deadlines.
- Contradictory requests.
- Invalid input.
- Prompt-injection attempts.

Measure:

- Item extraction accuracy.
- Quantity extraction accuracy.
- Missing-field detection.
- Schema validity.
- Numeric consistency.

Use mocked provider responses for deterministic unit tests.

Use separate explicitly invoked local Ollama integration tests for real inference.

Do not call cloud LLM APIs.

### Failure tests

Test:

- Ollama unavailable.
- DynamoDB unavailable.
- Weather API timeout.
- Stale weather data.
- Invalid LLM JSON.
- Solver timeout.
- Unauthorised access.
- Duplicate reservations.
- Missing knowledge documents.

### Frontend tests

Test:

- Form validation.
- API errors.
- Loading and empty states.
- Role-specific navigation.
- Claim conflict handling.
- Request confirmation.
- Allocation approval.

### Test reporting

Run actual tests.

Report:

- Passed tests.
- Failed tests.
- Skipped tests.
- Unverified integrations.
- Known limitations.

Do not claim complete test coverage unless measured.

---

## 18. SECURITY AND RELIABILITY

Implement:

- Backend role-based authorisation.
- Organisation-level access restrictions.
- Pydantic request validation.
- Safe error responses.
- Controlled development authentication.
- Production JWT validation.
- Idempotency.
- Optimistic concurrency control.
- DynamoDB transactions.
- Bounded network retries.
- HTTP timeouts.
- Rate limiting or equivalent protection for AI endpoints.
- Audit logs.
- Input size limits.
- Prompt-injection resistance.
- Dependency health checks.
- Secure configuration management.

Treat both natural-language requests and retrieved documents as untrusted content.

Never allow LLM-generated tool arguments to bypass business validation.

Never collect unnecessary beneficiary names, identity documents, precise household addresses or medical records.

Use aggregate shelter-level requirements.

Do not expose internal exception stack traces to users in production.

Do not use broad CORS wildcard settings in production.

---

## 19. PERFORMANCE AND COST OPTIMISATION

Optimise for an ordinary development laptop.

- Use one local LLM.
- Load the model only through Ollama.
- Do not duplicate model weights.
- Use lightweight BM25 retrieval.
- Cache weather responses.
- Limit context size.
- Limit output tokens.
- Use bounded agent tool calls.
- Use bounded optimisation runtime.
- Avoid unnecessary polling.
- Use TanStack Query caching.
- Lazy-load heavy frontend pages where useful.
- Use DynamoDB access patterns instead of repeated unrestricted scans.
- Use a small demonstration dataset.
- Do not introduce Kubernetes.
- Do not introduce GPU cloud infrastructure.
- Do not create a managed OpenSearch cluster for this MVP.

Document approximate deployment cost drivers.

Do not guarantee zero AWS charges.

---

## 20. IMPLEMENTATION PHASES

Follow these phases in order.

### Phase 0 — Environment verification

Inspect the current workspace and installed software.

Verify:

- Python version.
- Node.js and npm.
- Git.
- Docker.
- Ollama.
- Available disk space.
- Qwen3 model availability.
- Local model response.

Create an implementation plan and dependency compatibility report.

Do not silently install incompatible system software.

### Phase 1 — Project foundation

Create:

- Monorepo.
- Frontend scaffold.
- FastAPI backend scaffold.
- Environment configuration.
- Docker Compose.
- DynamoDB repository foundation.
- Logging.
- Error handling.
- Health endpoints.

Verify frontend-backend connectivity.

### Phase 2 — Database and business entities

Create:

- DynamoDB tables.
- Data models.
- Repository classes.
- Seed scripts.
- Inventory APIs.
- Relief request APIs.
- Development authentication.

Verify persistent CRUD operations.

### Phase 3 — Core frontend

Build:

- Navigation.
- Dashboard.
- Inventory page.
- Relief request page.
- Coordinator interface.
- Volunteer interface.

Connect every core page to actual backend APIs.

### Phase 4 — Local AI integration

Implement:

- Ollama provider.
- Provider factory.
- Structured output schemas.
- Multilingual extraction.
- Missing-field detection.
- Manual confirmation workflow.
- Local model tests.

Verify that no external LLM provider can be invoked.

### Phase 5 — Kit allocation

Implement:

- Kit templates.
- Compatibility matching.
- Greedy allocation.
- CP-SAT optimisation.
- Plan validation.
- Allocation planner UI.
- Shortage calculations.

Run deterministic benchmark tests.

### Phase 6 — Distributed-system reliability

Implement:

- Atomic approval.
- Inventory reservation.
- Volunteer claims.
- Idempotency.
- Assignment lifecycle.
- Inventory release.

Run concurrency integration tests.

This phase is mandatory.

### Phase 7 — Weather and replanning

Implement:

- Weather fixtures.
- Open-Meteo adapter.
- Forecast caching.
- Risk engine.
- Replanning proposals.
- Coordinator approval.
- Weather dashboard.

Verify normal and severe snowfall demonstration scenarios.

### Phase 8 — AI enhancements

Implement:

- Allocation explanations.
- Lightweight RAG.
- Strands Agents integration.
- Tool validation.
- Source citations.

Ensure the core system can still operate if agentic AI or RAG is temporarily unavailable.

### Phase 9 — Analytics and UI polish

Implement:

- Actual analytics calculations.
- Charts.
- Notification panel.
- Responsive improvements.
- Loading and error states.
- Accessibility checks.

### Phase 10 — AWS deployment readiness

Prepare:

- Bedrock provider.
- Cognito production configuration.
- AWS SAM template.
- Lambda handler.
- Weather handler.
- S3 storage adapter.
- EventBridge integration.
- SNS adapter.
- Amplify build configuration.
- Deployment documentation.

Validate infrastructure and build packages locally.

Do not deploy until authorised.

### Phase 11 — Final testing and documentation

Run:

- Backend tests.
- Frontend tests.
- Concurrency tests.
- Real local LLM smoke tests.
- End-to-end workflow tests.
- Production build.
- Infrastructure validation.

Fix discovered critical issues.

Create final documentation.

---

## 21. FEATURE PRIORITY

### P0 — Mandatory

- Inventory management.
- NGO requirements.
- Local LLM extraction.
- Human confirmation.
- Complete winter kit optimisation.
- Deterministic allocation validation.
- Atomic reservations.
- Volunteer claims.
- Delivery lifecycle.
- Weather-aware replanning.
- Working frontend-backend integration.
- AWS deployment readiness.

### P1 — Competitive enhancements

- Strands Agents orchestration.
- Lightweight RAG.
- CP-SAT comparison.
- Explainable allocation.
- Notifications.
- Impact analytics.
- Cognito integration.
- EventBridge automation.

### P2 — Optional

- Advanced map features.
- Exportable reports.
- Additional language support.
- More sophisticated scheduling.
- Advanced accessibility enhancements.

Do not implement P2 features before P0 is functioning.

If time becomes limited, preserve the four core innovations rather than increasing feature count.

---

## 22. DOCUMENTATION REQUIREMENTS

Create a comprehensive README containing:

- Project introduction.
- Problem statement.
- Core innovation.
- Features.
- Architecture diagram.
- Technology stack.
- Prerequisites.
- Local setup instructions.
- Ollama setup.
- Database setup.
- Environment configuration.
- Running the frontend.
- Running the backend.
- Seeding demonstration data.
- Running tests.
- AWS deployment instructions.
- API documentation.
- Known limitations.
- Data sources.
- AI tools used.
- Third-party library attribution.
- License information.

Create Mermaid diagrams for:

- High-level architecture.
- Local development architecture.
- AWS architecture.
- End-to-end data flow.
- AI needs extraction sequence.
- RAG pipeline.
- Atomic reservation sequence.
- Volunteer claim sequence.
- Delivery state machine.
- Weather replanning flow.
- Logical data model.

Maintain `DEVELOPMENT_STATUS.md` with completed, pending and blocked modules.

Document design decisions and deviations from this specification.

---

## 23. FINAL ACCEPTANCE CRITERIA

The project is complete only when:

1. The application starts locally with documented instructions.
2. The frontend communicates with the actual backend.
3. DynamoDB Local persists operational data.
4. Qwen3 performs real local inference.
5. No cloud LLM API is used during development.
6. Multilingual requests become validated structured requirements.
7. Compatible winter kits are calculated correctly.
8. Allocation never exceeds inventory or confirmed demand.
9. Atomic approval updates all related resources consistently.
10. Concurrent volunteer claims result in one valid winner.
11. Duplicate operations do not cause repeated deductions.
12. Assignment state transitions are validated.
13. Weather disruption generates a genuine replanning proposal.
14. Coordinator approval is required before applying consequential changes.
15. AI explanations are grounded in actual allocation results.
16. RAG provides citations or explicitly states insufficient evidence.
17. Analytics reflect real stored data.
18. Core failure conditions are handled gracefully.
19. AWS deployment files exist and are validated where possible.
20. Local LLM model weights are excluded from deployment.
21. Secrets are not present in the Git repository.
22. Actual test results and known limitations are documented.
23. The four killer features are demonstrable within a three-minute video.

---

## 24. FINAL CURSOR INSTRUCTIONS

Do not merely generate a plan or explain the implementation.

Actually create the files, implement the application, execute the code, run tests and resolve errors within the authorised development workspace.

Proceed phase by phase.

Before starting each phase:

- Inspect existing files.
- Review relevant dependencies.
- Identify integration requirements.

After completing each phase:

- Run relevant commands.
- Test the implementation.
- Fix critical issues.
- Update DEVELOPMENT_STATUS.md.

Do not replace working modules unnecessarily.

Do not use mock implementations in production paths.

Use mocks only for clearly labelled tests and demonstration data providers.

Do not create additional features that conflict with this specification.

Ask for clarification only when blocked by an essential decision that cannot safely be inferred, such as hardware incompatibility, missing credentials, required paid resources or permission to deploy.

Do not run destructive commands, reset databases containing user data, push to remote repositories or deploy cloud resources without explicit permission.

The final product must represent actual working software.

Begin with Phase 0: inspect the development environment, validate compatibility and produce the implementation plan. Then proceed through the phases in order as permitted.

**Build Chillai Relay as an intelligent humanitarian logistics system, not as a generic AI-generated CRUD application.**

**Core philosophy:**

LLM understands.

RAG provides evidence.

Agents coordinate.

Algorithms optimise.

DynamoDB guarantees transactional consistency.

AWS executes.

Humans approve.