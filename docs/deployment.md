# Deployment

This project can be tested locally using FastAPI and Visual Studio Code's Port Forwarding feature before deploying to Azure.

## Prerequisites

* Python 3.11 or later
* Visual Studio Code
* Python extension for Visual Studio Code
* Azure AI Search
* Azure Storage Account
* Azure Blob Storage container
* An environment variable named `AZURE_STORAGE_CONNECTION_STRING`

## Install dependencies

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux/macOS
source .venv/bin/activate

pip install -r requirements.txt
```

## Configure the environment

Copy `.env.example` to `.env` (or set the environment variable in your terminal) and provide your Azure Storage connection string.

Example:

```text
AZURE_STORAGE_CONNECTION_STRING=DefaultEndpointsProtocol=https;AccountName=<storage-account>;AccountKey=<storage-key>;EndpointSuffix=core.windows.net
```

## Run the application

Start the FastAPI application:

```bash
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

The API will be available locally at:

```
http://localhost:8000
```

Swagger UI is available at:

```
http://localhost:8000/docs
```

## Expose the application using Visual Studio Code

If you're using Visual Studio Code with Remote Development, Dev Containers, GitHub Codespaces, or another environment that supports port forwarding:

1. Start the FastAPI application.
2. Open the **Ports** panel in Visual Studio Code.
3. Locate port **8000**.
4. Right-click the port and choose **Port Visibility** → **Public** (or **Forward Port** if it is not already forwarded).
5. Copy the forwarded HTTPS URL.

Example:

```
https://<generated-host>.app.github.dev
```

or

```
https://<generated-host>.azurewebsites.net
```

depending on your development environment.

## Update the Azure AI Search skillset

Replace the `uri` property of the `WebApiSkill` with your forwarded public URL:

```json
"uri": "https://<forwarded-url>/api/customskill"
```

For example:

```json
"uri": "https://<generated-host>.app.github.dev/api/customskill"
```

Azure AI Search must be able to reach the endpoint over HTTPS.

## Test the endpoint

Verify the service is running:

```
GET /
```

Expected response:

```json
{
  "status": "running",
  "service": "Azure AI Search Custom Skill"
}
```

Then test the custom skill endpoint:

```
POST /api/customskill
```

using the sample payload in `skillset/sample-request.json`.

## Notes

* Public port forwarding is intended for development and testing.
* The forwarded URL may change when the development environment restarts.
* If the forwarded URL changes, update the `uri` in your Azure AI Search skillset before running the indexer again.
* For production deployments, host the application in a service such as Azure App Service, Azure Container Apps, or Azure Functions with a stable HTTPS endpoint.
