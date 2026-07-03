"""
Azure AI Search Custom Web API Skill

This FastAPI application implements a custom Web API skill for Azure AI Search.
It is designed to enrich search index documents by retrieving metadata from
Azure Blob Storage based on the blob URL provided by the search indexer.

Key functionality:
------------------
- Receives requests from Azure AI Search skillsets in the standard format:
  {
    "values": [
      {
        "recordId": "...",
        "data": {
          "blobUrl": "https://<storage-account>.blob.core.windows.net/<container>/<blob>"
        }
      }
    ]
  }

- Extracts blob metadata from Azure Blob Storage using the Azure SDK
- Retrieves the `azure_url` field from blob metadata
- Returns enriched results back to Azure AI Search for indexing

Metadata Requirement:
---------------------
This skill expects blobs in Azure Blob Storage to contain user-defined
metadata in the form of key-value pairs.

Specifically, it expects:

- azure_url: A custom metadata field stored on the blob

Example blob metadata:
{
  "azure_url": "https://contoso.com/document/123"
}

This metadata must be set at the time of blob upload or updated later using
Azure Storage SDK, Azure Portal, or Azure CLI.

If the metadata is missing, the skill returns a warning and the field will
be null in the search index.

Architecture:
-------------
Azure Blob Storage
        ↓
Azure AI Search Indexer
        ↓
Custom Web API Skill (this service)
        ↓
Azure Blob Storage SDK (metadata lookup)
        ↓
Enriched fields returned to Azure AI Search index

Endpoints:
----------
GET  /                -> Health check endpoint
POST /api/customskill -> Azure AI Search Web API Skill endpoint

Configuration:
--------------
The application requires the following environment variable:

- AZURE_STORAGE_CONNECTION_STRING:
  Connection string for Azure Blob Storage access

Security Notes:
---------------
- No credentials are hardcoded in the source code
- Configuration is loaded from environment variables
- Suitable for deployment to Azure App Service, Container Apps,
  or local development with VS Code port forwarding

Author:
-------
Vaibhav Kulshrestha

License:
--------
MIT License
"""

import logging
import os
from typing import Any

from azure.core.exceptions import AzureError, ResourceNotFoundError
from azure.storage.blob import BlobServiceClient
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel

# ---------------------------------------------------------------------
# Environment setup
# ---------------------------------------------------------------------

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------
# FastAPI app
# ---------------------------------------------------------------------

app = FastAPI(
    title="Azure AI Search Custom Skill",
    version="1.0.0",
    description="Custom Web API Skill for Azure AI Search",
)

# ---------------------------------------------------------------------
# Azure Storage configuration
# ---------------------------------------------------------------------

STORAGE_CONNECTION_STRING = os.getenv("AZURE_STORAGE_CONNECTION_STRING")

if not STORAGE_CONNECTION_STRING:
    raise RuntimeError(
        "AZURE_STORAGE_CONNECTION_STRING is required in environment variables."
    )

blob_service = BlobServiceClient.from_connection_string(STORAGE_CONNECTION_STRING)

# ---------------------------------------------------------------------
# Request models
# ---------------------------------------------------------------------


class SkillData(BaseModel):
    blobUrl: str


class SkillRecord(BaseModel):
    recordId: str
    data: SkillData


class SkillRequest(BaseModel):
    values: list[SkillRecord]


# ---------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------


def get_blob_metadata(blob_url: str) -> dict[str, Any]:
    """
    Retrieve metadata for a given Azure Blob URL.
    """

    try:
        parsed = blob_url.replace("https://", "").split("/", 1)

        if len(parsed) != 2:
            raise ValueError(f"Invalid blob URL: {blob_url}")

        host, path = parsed
        container_name, blob_name = path.split("/", 1)

        blob_client = blob_service.get_blob_client(
            container=container_name, blob=blob_name
        )

        properties = blob_client.get_blob_properties()
        return properties.metadata or {}

    except ResourceNotFoundError as ex:
        logger.error("Blob not found: %s", blob_url)
        raise ValueError("Blob not found.") from ex

    except AzureError as ex:
        logger.exception("Azure error while fetching blob metadata")
        raise RuntimeError("Azure Storage error occurred.") from ex


# ---------------------------------------------------------------------
# Health check endpoint
# ---------------------------------------------------------------------


@app.get("/")
def health() -> dict[str, str]:
    """
    Health check endpoint for local testing and deployment verification.
    """
    return {"status": "running", "service": "Azure AI Search Custom Skill"}


# ---------------------------------------------------------------------
# Custom Skill endpoint (Azure AI Search)
# ---------------------------------------------------------------------


@app.post("/api/customskill")
async def custom_skill(payload: SkillRequest) -> JSONResponse:
    """
    Azure AI Search Custom Web API Skill endpoint.

    Receives blob URLs, extracts metadata from Azure Blob Storage,
    and returns selected fields back to the search indexer.
    """

    results: list[dict[str, Any]] = []

    for record in payload.values:
        record_id = record.recordId
        blob_url = record.data.blobUrl

        try:
            logger.info("Processing recordId=%s", record_id)

            metadata = get_blob_metadata(blob_url)

            azure_url = metadata.get("azure_url")

            logger.info("Blob metadata: %s", metadata)
            logger.info("azure_url metadata: %s", azure_url)

            response: dict[str, Any] = {
                "recordId": record_id,
                "data": {"azure_url": azure_url},
            }

            if azure_url is None:
                response["warnings"] = [
                    {"message": "Blob metadata does not contain 'azure_url'."}
                ]

            results.append(response)

        except ValueError as ex:
            logger.warning("Value error for recordId=%s: %s", record_id, ex)

            results.append({"recordId": record_id, "errors": [{"message": str(ex)}]})

        except RuntimeError as ex:
            logger.error("Runtime error for recordId=%s", record_id)

            results.append({"recordId": record_id, "errors": [{"message": str(ex)}]})

        except Exception as ex:
            logger.exception("Unexpected error for recordId=%s", record_id)

            results.append(
                {
                    "recordId": record_id,
                    "errors": [{"message": "Unexpected error occurred."}],
                }
            )

    return JSONResponse(content={"values": results})


# ---------------------------------------------------------------------
# Local run entry point
# ---------------------------------------------------------------------

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
