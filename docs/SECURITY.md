# Security

## Authentication
- **App runtime:** Google Sign-in → JWT session (`AUTH_PROVIDER=google`)
- **Local testing:** `DEV_AUTH_ENABLED` may allow `X-User-Id` / `/auth/dev-login` — disable for stricter demos
- **SAM / future AWS path:** Cognito is documented for a fully AWS-native deploy; current UI uses Google + JWT

## Authorization
- Backend role-based access control (FastAPI `require_role`)
- Four roles: `coordinator`, `ngo`, `collection_centre`, `volunteer`
- Coordinator self-assign blocked; bootstrap emails + Settings approval flow

## Data Protection
- No unnecessary PII collection
- Aggregate shelter-level operational data
- No medical records or identity documents
- Secrets via `.env` (not committed); rotate any leaked API keys

## Concurrency Safety
- DynamoDB conditional writes (e.g. assignment claim)
- Optimistic version checking
- `TransactWriteItems` for atomic allocation approval
- Idempotency keys where applicable

## AI Safety
- LLM outputs validated via Pydantic schemas
- Cloud providers (`groq` / `bedrock`) require `ALLOW_CLOUD_LLM=true`
- Extraction / allocation enter the system only after human confirm / approve
- Untrusted user text treated as data, not instructions
- Input size limits on endpoints
- Weather **Simulate** gated by demo/production settings
