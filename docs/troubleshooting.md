# Troubleshooting

## 400 Bad Request

Ensure the request contains

```json
{
  "values": []
}
```

---

## Invalid Blob URL

Verify that

```
metadata_storage_path
```

contains a valid Azure Blob Storage URL.

---

## Authentication Failed

Verify

```
AZURE_STORAGE_CONNECTION_STRING
```

is configured correctly.

---

## Metadata Missing

Ensure the blob has metadata similar to

```
azure_url=https://contoso.com/page
```

---

## Azure AI Search Timeout

Increase the skill timeout if required.

Example

```
PT60S
```

---

## Local Testing

Run

```bash
uvicorn app:app --reload
```

Open

```
http://localhost:8000/docs
```

FastAPI automatically exposes Swagger UI for testing.