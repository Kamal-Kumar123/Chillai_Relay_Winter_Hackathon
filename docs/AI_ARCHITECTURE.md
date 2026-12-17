# AI Architecture

## LLM Provider Abstraction

```
app/ai/
├── base.py          # BaseLLMProvider interface
├── factory.py       # Provider factory (ollama | bedrock | groq)
├── schemas.py       # Pydantic schemas for structured output
├── prompts.py       # Task-specific prompt templates
├── extraction.py    # Multilingual needs extraction (+ fallback)
├── explanation.py   # Allocation explanation (+ weather risk)
├── agent.py         # Relief orchestration agent
├── tools.py         # Agent tool definitions
└── providers/
    ├── ollama_provider.py     # Local offline
    ├── bedrock_provider.py    # AWS Bedrock (future / hackathon)
    └── groq_provider.py       # Groq cloud (current demo default)
```

## Extraction Flow

```mermaid
sequenceDiagram
    User->>API: POST /requests/extract {text}
    API->>LLM: Structured extraction (Groq/Bedrock/Ollama)
    alt success
        LLM-->>API: Items + missing fields (extraction_mode=ai)
    else failure
        API->>API: Keyword fallback (extraction_mode=fallback)
    end
    API-->>User: Editable review form
    User->>API: POST /requests (pending_confirmation)
    User->>API: POST /requests/{id}/confirm
```

## RAG Pipeline

```mermaid
graph LR
    Doc[PDF/TXT/MD Upload] --> Extract[Text Extraction]
    Extract --> Chunk[Chunks]
    Chunk --> BM25[BM25 Index]
    
    Query[User Query] --> Tokenize[Tokenize]
    Tokenize --> BM25
    BM25 --> TopK[Top passages]
    TopK --> LLM[LLM generation]
    LLM --> Answer[Answer + inline Source cites]
```

## Environment Enforcement

- `ALLOW_CLOUD_LLM=false` blocks cloud providers (Groq / Bedrock) — forces Ollama or failure  
- Tests force fixture weather and typically Ollama/blocked cloud  
- `LLM_MAX_OUTPUT_TOKENS` should be high enough for reasoning models (e.g. 4096 for gpt-oss)  
