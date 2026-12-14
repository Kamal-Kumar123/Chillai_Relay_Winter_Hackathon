# Security

## Authentication
- **Development:** Header-based dev auth (`X-User-Id`)
- **Production:** Amazon Cognito JWT tokens

## Authorization
- Backend role-based access control
- Four roles: coordinator, ngo, collection_centre, volunteer
- Enforced via FastAPI dependencies

## Data Protection
- No unnecessary PII collection
- Aggregate shelter-level data only
- No medical records or identity documents
- Credentials never in source code

## Concurrency Safety
- DynamoDB conditional writes
- Optimistic version checking
- TransactWriteItems for atomic operations
- Idempotency records prevent duplicate mutations

## AI Safety
- LLM outputs validated via Pydantic
- Cloud LLM blocked in development
- Prompt injection resistance
- AI decisions require human approval
- Input size limits on all endpoints
