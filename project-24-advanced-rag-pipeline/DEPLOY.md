# Deploy Project 24 (Advanced RAG) — Azure Container Apps

Minimal path to put the upgraded RAG stack on Azure. Ollama is heavy; for a first deploy you can:

- **Option A (recommended demo):** deploy **backend + frontend** and point `NLP_SERVICE_URL` at a VM/GPU box running Ollama + rag-service, **or**
- **Option B:** run rag-service with a small CPU model host and accept slower answers.

This guide uses **Option A** shape: three containers when GPU/Ollama is available on the host network.

## Prerequisites

- Azure CLI (`az`) logged in: `az login`
- Docker installed
- Resource group + Container Apps environment
- An Ollama endpoint reachable from the rag-service container

```bash
az group create -n rg-nlp-rag -l eastus
az containerapp env create -n env-nlp-rag -g rg-nlp-rag -l eastus
```

## 1. Build & push images (GitHub Container Registry or ACR)

```bash
# Example with ACR
az acr create -n youracrnlp -g rg-nlp-rag --sku Basic
az acr login -n youracrnlp

docker build -f docker/Dockerfile.rag-service -t youracrnlp.azurecr.io/rag-service:v1 ./rag-service
docker build -f docker/Dockerfile.backend -t youracrnlp.azurecr.io/rag-backend:v1 ./backend
docker build -f docker/Dockerfile.frontend -t youracrnlp.azurecr.io/rag-frontend:v1 ./frontend

docker push youracrnlp.azurecr.io/rag-service:v1
docker push youracrnlp.azurecr.io/rag-backend:v1
docker push youracrnlp.azurecr.io/rag-frontend:v1
```

## 2. Deploy rag-service

```bash
az containerapp create \
  -n rag-service -g rg-nlp-rag --environment env-nlp-rag \
  --image youracrnlp.azurecr.io/rag-service:v1 \
  --target-port 8001 --ingress internal \
  --env-vars OLLAMA_BASE_URL=http://YOUR_OLLAMA_HOST:11434 INDEX_DIR=/data/indexes \
  --cpu 2.0 --memory 4.0Gi
```

Attach a volume for `/data/indexes` if you want persistence across revisions (Azure Files).

## 3. Deploy backend (API key required)

```bash
az containerapp create \
  -n rag-backend -g rg-nlp-rag --environment env-nlp-rag \
  --image youracrnlp.azurecr.io/rag-backend:v1 \
  --target-port 8000 --ingress external \
  --env-vars \
    NLP_SERVICE_URL=https://rag-service.internal:8001 \
    API_KEY=change-me-strong-key \
    ALLOWED_ORIGINS='["https://YOUR_FRONTEND_URL"]' \
  --cpu 0.5 --memory 1.0Gi
```

Note the external FQDN from the command output.

## 4. Deploy frontend

Rebuild frontend with production API URL / key baked in (CRA reads `REACT_APP_*` at build time):

```bash
# In frontend/
# REACT_APP_API_URL=https://rag-backend.<fqdn>
# REACT_APP_API_KEY=change-me-strong-key
docker build -f docker/Dockerfile.frontend -t youracrnlp.azurecr.io/rag-frontend:v1 ./frontend
docker push youracrnlp.azurecr.io/rag-frontend:v1

az containerapp create \
  -n rag-frontend -g rg-nlp-rag --environment env-nlp-rag \
  --image youracrnlp.azurecr.io/rag-frontend:v1 \
  --target-port 80 --ingress external \
  --cpu 0.25 --memory 0.5Gi
```

## 5. Smoke test

```bash
curl -H "X-API-Key: change-me-strong-key" \
  https://rag-backend.<fqdn>/health

curl -H "X-API-Key: change-me-strong-key" \
  -H "Content-Type: application/json" \
  -d "{\"text\":\"RAG is retrieval augmented generation.\",\"source\":\"smoke\"}" \
  https://rag-backend.<fqdn>/api/v1/rag/ingest
```

## Security checklist

- Rotate `API_KEY` away from `dev-rag-key`
- Restrict `ALLOWED_ORIGINS` to the frontend URL
- Keep rag-service ingress **internal**
- Do not commit real keys; use Container Apps secrets

## AWS alternative (sketch)

Same three images on **ECS Fargate** + ALB; store index on EFS; put Ollama on an EC2 GPU instance and set `OLLAMA_BASE_URL`.
