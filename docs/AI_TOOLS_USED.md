# AI Tools Used

## Development assistance
- **Cursor IDE** with AI coding assistants (architecture, implementation, debugging)

## Application runtime AI

| Provider | When | Models / notes |
|----------|------|----------------|
| **Groq** | Default cloud demo (`LLM_PROVIDER=groq`) | e.g. `openai/gpt-oss-120b` — extraction, explain, RAG answers |
| **Amazon Bedrock** | AWS path (`LLM_PROVIDER=bedrock`) | e.g. `amazon.nova-micro-v1:0` — kept for hackathon / future |
| **Ollama** | Offline / local (`LLM_PROVIDER=ollama`) | e.g. `qwen3:8b` |

Shared:
- **rank-bm25** — BM25 retrieval for Knowledge RAG  
- **Google OR-Tools CP-SAT** — allocation optimiser (with greedy fallback)  
- Custom tool-routing agent for orchestration (`/ai/orchestrate`)  

Fallbacks: if the LLM call fails, extraction / explanation / RAG use **deterministic keyword / template** responses so demos still run.

## Configuration

```env
LLM_PROVIDER=groq          # or bedrock | ollama
LLM_MODEL=openai/gpt-oss-120b
ALLOW_CLOUD_LLM=true       # required for groq / bedrock
GROQ_API_KEY=...           # when using groq
```

## Not used as primary app LLM
- OpenAI ChatGPT API (as the product backend)
- Google Gemini API
- Anthropic Claude API (as the product backend)

## Production direction
- Prefer **Amazon Bedrock** for AWS-native demos when account quota is available  
- Groq remains a practical cloud LLM for demos while Bedrock quota is pending  
