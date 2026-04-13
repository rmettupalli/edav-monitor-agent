# EDAV Resource Monitor Deployment Instructions

## Purpose
This guide describes how to deploy EDAV Resource Monitor using the shared container image pattern defined for this repository:
- one long-running API workload
- one scheduled daily scan workload
- both workloads use the same image with different startup commands

This repository does not provision Azure resources. Platform resources must be created outside this repo.

This deployment model supports the initiative described in `docs/plan/initiative-proposal.md` and the runtime design in `docs/plan/architecture.md`.

## Deployment Model
- Image source: repository root `Dockerfile`
- API command: `uvicorn app.main:app --host 0.0.0.0 --port 8000`
- Daily job command: `python -m app.jobs.daily_scan`
- Data store: Azure Cosmos DB
- AuthN/AuthZ: Azure AD bearer tokens in production (`AUTH_ENABLED=true`)
- Azure access: managed identity (recommended)

## Prerequisites
1. Docker installed on the build runner.
2. Azure Container Registry (or another OCI registry) available for image push.
3. Two container execution targets:
- API hosting target (for the FastAPI service).
- Scheduled target (for the daily scan job).
4. Azure Cosmos DB provisioned with the required database and containers.
5. Managed identity assigned to both API and job workloads.
6. Azure RBAC granted to managed identity on monitored subscriptions:
- `Reader`
- `Monitoring Reader`

## Required Platform Resources
Create these outside this repository (Azure portal or external Terraform):
- container hosting target for API
- scheduled execution target for daily job
- container registry
- Cosmos DB account
- Cosmos database and containers
- managed identity and RBAC
- centralized logging sink

Cosmos requirements:
- Database: set through `COSMOS_DATABASE_NAME`.
- Containers:
  - `config`
  - `runs`
  - `active_findings`
  - `finding_events`

## Environment Variables
Use root `.env.example` as the starting point and provide the same values to both API and daily job workloads (unless noted).

Core runtime variables:
- `APP_NAME` (example: `EDAV Resource Monitor API`)
- `ENVIRONMENT` (production for deployed environments)
- `LOG_LEVEL` (`INFO` or `DEBUG` as needed)
- `API_PREFIX` (default `/api/v1`)
- `API_ALLOWED_ORIGINS` (set explicit origins in production)
- `DEFAULT_TENANT_ID` (tenant domain or ID)
- `AUTH_ENABLED` (`true` in production)
- `AUTH_ISSUER` (required when auth is enabled)
- `AUTH_AUDIENCE` (required when auth is enabled)

Monitoring behavior:
- `DEFAULT_SCANNER_TIMEZONE`
- `DAILY_SCAN_HOUR`
- `DAILY_SCAN_MINUTE`
- `JOB_LOOKBACK_HOURS`
- `PRIVATE_ENDPOINT_GRACE_HOURS`
- `UNATTACHED_DISK_GRACE_HOURS`

Current broad v1 signals:
- disconnected private endpoints
- unattached managed disks
- public network enabled resources
- deallocated virtual machines
- orphaned network security groups
- critical alerts and Azure health signals

Cosmos settings:
- `COSMOS_ACCOUNT_URI` (required for Cosmos mode)
- `COSMOS_DATABASE_NAME` (must match provisioned DB)
- `COSMOS_CONFIG_CONTAINER` (default `config`)
- `COSMOS_RUNS_CONTAINER` (default `runs`)
- `COSMOS_FINDINGS_CONTAINER` (default `active_findings`)
- `COSMOS_EVENTS_CONTAINER` (default `finding_events`)
- `COSMOS_KEY` (optional when using managed identity)

Execution mode:
- `USE_IN_MEMORY_REPOSITORY=false` for deployed environments
- `AZURE_USE_MANAGED_IDENTITY=true` (recommended)

Notes:
- If `COSMOS_ACCOUNT_URI` is unset, the app falls back to in-memory repository mode.
- Repository defaults in code and `.env.example` differ for `COSMOS_DATABASE_NAME`; always set this explicitly in deployment configuration.

## Build the Image
From repository root on Windows PowerShell:

```powershell
./scripts/build-image.ps1 -Tag edav-resource-monitor:local
```

Or build directly with Docker:

```powershell
docker build -t edav-resource-monitor:local -f Dockerfile .
```

## Validate Image Locally
Run the smoke script (starts container, checks `/health`, checks `/openapi.json`):

```powershell
./scripts/smoke-local.ps1 -Image edav-resource-monitor:local -Port 8000
```

Expected result: `Smoke test passed.`

## Test Locally
Use this flow before pushing a new image tag.

### 1) Run backend unit tests

From the `api` directory:

```powershell
python -m pip install -r requirements.txt
pytest
```

### 2) Run the API locally (in-memory mode)

This mode does not require Cosmos DB and is best for quick functional validation.

From repository root:

```powershell
$env:AUTH_ENABLED="false"
$env:USE_IN_MEMORY_REPOSITORY="true"
$env:STATIC_ASSETS_DIR=""

python -m pip install -e ./api
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

In a second terminal, verify API behavior:

```powershell
Invoke-RestMethod http://localhost:8000/health
Invoke-RestMethod http://localhost:8000/openapi.json | Out-Null
Invoke-RestMethod http://localhost:8000/api/v1/runs
Invoke-RestMethod -Method Post -Uri http://localhost:8000/api/v1/runs -ContentType 'application/json' -Body '{"triggerType":"manual"}'
```

### 3) Optional: run web UI against local API

From the `web` directory:

```powershell
npm install
npm run start
```

The Angular proxy forwards `/api` requests to `http://localhost:8000`. Open `http://localhost:4200` and verify:
- dashboard loads
- findings and runs pages render
- manual run appears in the UI after triggering a run

### 4) Run the scheduled job entrypoint locally

With the same environment as API local testing (or Cosmos variables if validating persistence):

```powershell
python -m app.jobs.daily_scan
```

Verify one new run exists:

```powershell
Invoke-RestMethod http://localhost:8000/api/v1/runs
```

### 5) Container parity check

Re-run the container smoke test to ensure local code behavior matches the built image:

```powershell
./scripts/smoke-local.ps1 -Image edav-resource-monitor:local -Port 8000
```

## Tag and Push Image
Example commands (replace placeholders):

```powershell
$Registry = "<registry>.azurecr.io"
$Image = "edav-resource-monitor"
$Tag = "v2026.03.23.1"

docker tag edav-resource-monitor:local "$Registry/$Image:$Tag"
docker push "$Registry/$Image:$Tag"
```

## Configure API Workload
Deploy or update the API workload to use the pushed image.

Runtime contract:
- Image: `<registry>/<image>:<tag>`
- Port: `8000`
- Startup command:

```text
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

- Environment variables: provide full set above.
- Identity: attach managed identity with required RBAC.

Health endpoints:
- `/health`
- `/health/ready`

## Configure Daily Scan Workload
Deploy or update the scheduled workload to use the same image.

Runtime contract:
- Image: same as API workload
- Startup command:

```text
python -m app.jobs.daily_scan
```

- Environment variables: same baseline as API (must include Cosmos and tenant settings).
- Trigger: once per day (scheduler owned by platform runtime).
- Identity: same RBAC requirements as API.

## Post-Deploy Validation
1. Validate API health endpoint returns healthy.
2. Validate API OpenAPI document loads.
3. Trigger a manual run through the API and confirm run creation.
4. Confirm daily job writes run and findings data to Cosmos.
5. Verify dashboard reads latest run and findings.
6. Verify the deployed experience reflects the broad multi-signal EDAV Resource Monitor scope rather than a private-endpoint-only view.

Example manual run trigger:

```http
POST /api/v1/runs
Content-Type: application/json

{
  "triggerType": "manual"
}
```

## First-Time Scope Seed (Production Baseline)
Seed target scope after deployment:
- Subscription: `1071a2c5-75b6-4059-be02-682d40890dde`
- Resource group: `ocio-dav-prd`

Use API endpoints:
- `POST /api/v1/subscriptions`
- `POST /api/v1/resource-groups`

Example payloads:

```json
{
  "subscriptionId": "1071a2c5-75b6-4059-be02-682d40890dde",
  "displayName": "EDAV Production",
  "enabled": true,
  "resourceGroupMode": "allow_list"
}
```

```json
{
  "subscriptionId": "1071a2c5-75b6-4059-be02-682d40890dde",
  "resourceGroupName": "ocio-dav-prd",
  "resourceGroupId": "/subscriptions/1071a2c5-75b6-4059-be02-682d40890dde/resourceGroups/ocio-dav-prd",
  "enabled": true,
  "inheritChecks": true
}
```

## Rollback
If a deployment causes regressions:
1. Re-point API workload to the previous known-good image tag.
2. Re-point scheduled job workload to the same previous image tag.
3. Re-run health checks and a manual run.
4. Confirm Cosmos writes and dashboard reads are restored.

## Troubleshooting
- API not healthy:
  - check workload startup command and port mapping
  - verify required environment variables are present
- Empty dashboard:
  - check scope seed documents in `config`
  - confirm API can access Cosmos
- Job run conflict or stale data:
  - inspect `runs` container for lock documents (`id` starts with `lock:`)
  - confirm prior run completed and lock was released
- Azure data missing:
  - verify managed identity has `Reader` and `Monitoring Reader` on monitored subscriptions
- Auth failures:
  - confirm `AUTH_ENABLED=true`, issuer/audience values, and token app roles

## Broad v1 Monitoring Scope
The deployed application should be treated as a broad resource-monitoring service, not a single-check pilot. The expected v1 signal families are:
- private endpoint connection issues
- unattached managed disks
- public network enabled resources
- deallocated virtual machines
- orphaned network security groups
- critical alerts plus service and resource health signals

## Related Documents
- `docs/plan/initiative-proposal.md`
- `docs/plan/architecture.md`
- `docs/plan/runbook.md`
