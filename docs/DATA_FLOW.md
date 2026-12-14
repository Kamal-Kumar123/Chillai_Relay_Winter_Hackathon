# Data Flow

## End-to-End Allocation Flow

```mermaid
sequenceDiagram
    participant NGO
    participant API
    participant AI as Ollama/Qwen3
    participant Engine as Allocation Engine
    participant DB as DynamoDB
    participant Coord as Coordinator
    participant Vol as Volunteer

    NGO->>API: Submit text request (Hindi/Hinglish)
    API->>AI: Extract structured requirements
    AI-->>API: Items, quantities, deadlines
    API-->>NGO: Review & edit extracted data
    NGO->>API: Confirm request
    API->>DB: Save confirmed request

    Coord->>API: Generate allocation plan
    API->>DB: Fetch inventory + requests
    API->>Engine: CP-SAT optimize
    Engine-->>API: Allocation + shortages
    API->>DB: Save plan (pending_approval)

    Coord->>API: Approve allocation
    API->>DB: TransactWriteItems (atomic)
    Note over DB: Update inventory, requests, create assignments
    DB-->>API: Transaction success
    API-->>Coord: Assignments created

    Vol->>API: Claim assignment
    API->>DB: Conditional update (status=OPEN)
    DB-->>API: Claim success (or 409 conflict)
    
    Vol->>API: Confirm pickup
    API->>DB: Update inventory (reserved→dispatched)
    
    Vol->>API: Mark delivered
    NGO->>API: Confirm receipt
    API->>DB: Update inventory (dispatched→delivered)
```

## Weather Replanning Flow

```mermaid
sequenceDiagram
    participant Scheduler as EventBridge
    participant Weather as Weather Lambda
    participant MeteoAPI as Open-Meteo
    participant DB as DynamoDB
    participant Risk as Risk Engine
    participant Coord as Coordinator

    Scheduler->>Weather: Trigger (every 30 min)
    Weather->>MeteoAPI: Fetch forecast
    MeteoAPI-->>Weather: Hourly data
    Weather->>Risk: Calculate risk indicators
    Risk-->>Weather: Risk assessment
    Weather->>DB: Save weather snapshot
    
    alt High/Severe Risk
        Weather->>DB: Create replanning proposal
        Weather->>Coord: Notify (weather risk)
        Coord->>DB: Review & approve proposal
        DB->>DB: Cancel affected assignments
    end
```
