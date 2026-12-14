# AWS Deployment

## Prerequisites
- AWS CLI configured
- AWS SAM CLI installed
- Docker for Lambda builds

## Deployment Steps

### 1. Build
```bash
cd infrastructure
sam build
```

### 2. Deploy
```bash
sam deploy --guided
```

### 3. Configure
Set environment variables:
- `LLM_PROVIDER=bedrock`
- `LLM_MODEL=<verified-bedrock-model-id>`
- `ALLOW_CLOUD_LLM=true`
- `AUTH_PROVIDER=cognito`
- `DEV_AUTH_ENABLED=false`

### Resources Created
- Lambda function (FastAPI + Mangum)
- API Gateway HTTP API
- 11 DynamoDB tables
- S3 bucket for documents
- EventBridge scheduler for weather
- IAM roles with least privilege

### Cost Drivers
- DynamoDB on-demand: Pay per request
- Lambda: Pay per invocation
- API Gateway: Pay per request
- Bedrock: Pay per token
- S3: Minimal for document storage

⚠️ Cannot guarantee zero charges. Monitor AWS Budgets.
