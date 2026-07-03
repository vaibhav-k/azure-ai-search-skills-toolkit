# Azure AI Search Custom Web API Skill

A sample Azure AI Search Custom Web API Skill built with FastAPI.

This skill retrieves Azure Blob Storage metadata using the `metadata_storage_path`
provided by Azure AI Search and returns selected metadata fields for indexing.

## Features

- FastAPI implementation
- Azure Blob Storage SDK
- Reads blob metadata
- Returns custom metadata (`azure_url`)
- Easy deployment to Azure App Service or Container Apps

---

## Blob Metadata Requirement

This project assumes that each blob in Azure Storage contains custom metadata.

### Required metadata keys

| Key        | Description |
|------------|-------------|
| azure_url  | External URL associated with the document |

### Example

When uploading a blob, set metadata like:

```json
{
  "azure_url": "https://contoso.com/doc/123"
}
```

---

## Architecture

```
Azure Blob Storage
        │
        │
        ▼
Azure AI Search Indexer
        │
        ▼
Custom Web API Skill
        │
        ▼
Azure Blob Storage SDK
        │
        ▼
Blob Metadata
        │
        ▼
Search Index
```

---

## Repository Structure

```
azure-ai-search-custom-skill/
├── app.py
├── requirements.txt
├── skillset/
├── docs/
└── images/
```

---

## Prerequisites

- Python 3.11+
- Azure AI Search
- Azure Storage Account
- Azure Blob Storage
- Azure OpenAI (optional if using embeddings)

---

## Installation

```bash
git clone https://github.com/<your-username>/azure-ai-search-custom-skill.git

cd azure-ai-search-custom-skill

python -m venv .venv

source .venv/bin/activate

pip install -r requirements.txt
```

---

## Environment Variables

Copy `.env.example`

```bash
cp .env.example .env
```

Fill in your Azure Storage connection string.

---

## Run locally

```bash
uvicorn app:app --reload
```

---

## Test

```
POST http://localhost:8000/api/customskill
```

Body:

See `skillset/sample-request.json`.

---

## Deployment

See `docs/deployment.md`.

---

## License

MIT