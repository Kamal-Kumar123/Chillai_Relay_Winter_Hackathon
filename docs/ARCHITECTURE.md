# Architecture

## High-Level Architecture

```mermaid
graph TB
    User[User Browser] --> Frontend[React + TypeScript]
    Frontend --> |HTTP/REST JWT| Backend[FastAPI + Uvicorn]
    Backend --> DynamoDB[DynamoDB Local / DynamoDB]
    Backend --> LLM[LLM: Groq / Bedrock / Ollama]
    Backend --> Weather[Open-Meteo API]
    Backend --> RAG[BM25 RAG Pipeline]
    
    subgraph Backend Services
        Backend --> InvService[Inventory Service]
        Backend --> ReqService[Request Service]
        Backend --> AllocEngine[Allocation Engine]
        Backend --> ResService[Reservation Service]
        Backend --> VolService[Volunteer Service]
        Backend --> WeatherService[Weather Service]
        Backend --> ReplanService[Replanning Service]
        Backend --> AnalyticsService[Analytics Service]
        Backend --> KitsService[Kits Service]
        Backend --> NotifService[Notifications]
    end
    
    subgraph AI Layer
        LLM --> Extraction[Needs Extraction]
        LLM --> Explanation[Allocation Explanation]
        LLM --> Agent[Relief Agent Tools]
        RAG --> Retrieval[Document Retrieval + Citations]
    end
    
    subgraph Optimization
        AllocEngine --> Greedy[Greedy Algorithm]
        AllocEngine --> CPSAT[CP-SAT Optimizer]
    end
```

## Hosted demo path (typical)

```
CloudFront (UI) → CloudFront (API) → EC2 FastAPI
                                         ├── DynamoDB Local (or AWS DynamoDB)
                                         ├── Groq / Bedrock
                                         └── Open-Meteo
```

Auth: **Google Sign-in + JWT** (app). SAM template may also describe Cognito for a future AWS-native path.

## AWS / SAM-oriented production sketch

```mermaid
graph TB
    Browser[User Browser] --> CF[CloudFront / Amplify]
    CF --> APIGW[API Gateway or EC2]
    APIGW --> App[FastAPI]
    App --> Bedrock[Amazon Bedrock]
    App --> DynamoDB[Amazon DynamoDB]
    App --> S3[Amazon S3]
    
    EventBridge[EventBridge Scheduler] --> WeatherJob[Weather refresh]
    WeatherJob --> OpenMeteo[Open-Meteo]
    WeatherJob --> DynamoDB
```

## Roles

| Role | Responsibility |
|------|----------------|
| Collection Centre | Accept / manage donated stock |
| NGO | Submit & confirm relief requests; confirm receipt |
| Coordinator | Weather, allocate, assign drivers, replan, analytics |
| Volunteer | Claim / pickup / deliver / report disruption |
