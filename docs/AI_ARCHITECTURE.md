# AI Architecture

## LLM Provider Abstraction

```
app/ai/
├── base.py          # BaseLLMProvider interface
├── factory.py       # Provider factory with env enforcement
├── schemas.py       # Pydantic schemas for structured output
├── prompts.py       # Task-specific prompt templates
├── extraction.py    # Multilingual needs extraction
├── explanation.py   # Allocation explanation generation
├── agent.py         # Relief orchestration agent
├── tools.py         # Agent tool definitions
└── providers/
    ├── ollama_provider.py    # Local (development)
    └── bedrock_provider.py   # AWS (production)
```

## Extraction Flow

```mermaid
sequenceDiagram
    User->>API: POST /requests/extract {text}
    API->>Ollama: Structured extraction with JSON schema
    Ollama-->>API: Extracted items + missing fields
    API->>Pydantic: Validate response
    API-->>User: ExtractionResponse with editable form
    User->>API: POST /requests (confirmed data)
```

## RAG Pipeline

```mermaid
graph LR
    Doc[PDF/Text Document] --> Extract[Text Extraction]
    Extract --> Chunk[300-500 word chunks]
    Chunk --> BM25[BM25 Index]
    
    Query[User Query] --> Tokenize[Tokenize]
    Tokenize --> BM25
    BM25 --> Top5[Top 5 Passages]
    Top5 --> Qwen3[Qwen3 Generation]
    Qwen3 --> Answer[Answer + Citations]
```

## Environment Enforcement

- `ALLOW_CLOUD_LLM=false` blocks ALL cloud providers
- Automated tests verify blocking
- No OpenAI, Gemini, Groq, or Bedrock in development
- Production uses Amazon Bedrock via Converse API
