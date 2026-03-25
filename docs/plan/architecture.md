# EDAV Monitor Agent Architecture

## Topology
- One shared container image.
- `edav-monitor-api`: long-running FastAPI service for UI and API traffic.
- `edav-monitor-job`: daily scheduled worker using the same application image.
- Azure hosting, registry, database, identity, and logging resources are provisioned outside this repo through the Azure portal or Terraform.

## Runtime Flow
1. UI requests data from the FastAPI API.
2. API reads scope, runs, findings, and suppressions from Cosmos DB.
3. Daily job loads monitored scopes and enabled checks from Cosmos DB.
4. Job queries Azure Resource Graph, validates candidates with ARM, and reads active alert/service-health data.
5. Job writes findings, events, and run summaries back to Cosmos DB.

## Provisioning Boundary
- This repo does not authoritatively provision Azure resources.
- Required Azure resources include a container runtime for the API, a scheduled runtime for the daily job, a Cosmos DB account/database, a container registry, and centralized logging.
- Those resources should be created either manually in the Azure portal or through Terraform maintained outside this repo.
- The application expects those dependencies to be injected through environment variables, managed identity, and deployment-time configuration.

## Backend Layers
- `api/`: FastAPI routes, auth, request/response models.
- `application/`: orchestration services and business rules.
- `domain/`: entities and enums.
- `infrastructure/`: Cosmos repositories, Azure SDK clients, logging, identity.
- `monitoring/`: check plugins, registry, orchestrator, dedupe logic.

## Cosmos DB
- Database: `edav-monitor-db`
- Containers: `config`, `runs`, `active_findings`, `finding_events`
- Partition key for all containers: `/tenantId`
- `active_findings` holds the live dashboard state.
- `finding_events` holds immutable history for audit and drill-down.

## Security
- Frontend uses Azure AD/MSAL redirect auth.
- FastAPI validates bearer tokens and enforces app roles.
- Managed identity is used for Azure Resource Graph, ARM, Alerts, and Cosmos access.
- Required subscription roles: `Reader` and `Monitoring Reader`.
- App roles: `Monitor.Reader`, `Monitor.Operator`, `Monitor.Admin`.

## Monitoring Checks
- `disconnected_private_endpoints`: private endpoint and private link connection state issues.
- Other planned checks are intentionally deferred until the private endpoint flow is validated end to end.

## Observability
- Structured JSON logs with `run_id`.
- Log Analytics receives API and job logs.
- Alerts should cover job failure, stale successful run age, and API availability.
