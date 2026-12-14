# Architecture

## High-Level Architecture

```mermaid
graph TB
    User[User Browser] --> Frontend[React + TypeScript]
    Frontend --> |HTTP/REST| Backend[FastAPI + Uvicorn]
    Backend --> DynamoDB[DynamoDB Local]
    Backend --> Ollama[Ollama + Qwen3 8B]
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
    end
    
    subgraph AI Layer
        Ollama --> Extraction[Needs Extraction]
        Ollama --> Explanation[Allocation Explanation]
        Ollama --> Agent[Relief Agent]
        RAG --> Retrieval[Document Retrieval]
    end
    
    subgraph Optimization
        AllocEngine --> Greedy[Greedy Algorithm]
        AllocEngine --> CPSAT[CP-SAT Optimizer]
    end
```

## AWS Production Architecture

```mermaid
graph TB
    Browser[User Browser] --> Amplify[AWS Amplify]
    Amplify --> Cognito[Amazon Cognito]
    Cognito --> APIGW[API Gateway HTTP API]
    APIGW --> Lambda[Lambda + FastAPI + Mangum]
    Lambda --> Bedrock[Amazon Bedrock]
    Lambda --> DynamoDB[Amazon DynamoDB]
    Lambda --> S3[Amazon S3]
    
    EventBridge[EventBridge Scheduler] --> WeatherLambda[Weather Lambda]
    WeatherLambda --> OpenMeteo[Open-Meteo API]
    WeatherLambda --> DynamoDB
    
    Lambda --> SNS[Amazon SNS]
    Lambda --> CloudWatch[CloudWatch]
```
