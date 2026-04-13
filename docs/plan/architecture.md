# EDAV Resource Monitor Architecture

## Summary
EDAV Resource Monitor is a daily Azure resource monitoring application for the EDAV estate. Its purpose is to discover signals that help teams reduce cost, optimize resource usage, identify orphaned resources, detect public exposure, and surface operational health issues before they become stale or expensive.

The current codebase already supports a broad v1 monitoring posture through a shared application image that serves the Angular UI, exposes a FastAPI API, and runs a scheduled scan job against Azure and Cosmos DB.

Companion diagram source: `docs/plan/architecture.drawio`
Management-facing proposal: `docs/plan/initiative-proposal.md`

Primary personas:
- `Solution architect`: defines monitored subscriptions, resource groups, and check-profile boundaries for the EDAV solution landscape.
- `EDAV engineer`: monitors daily posture, runs scans, triages findings, manages suppressions, and tracks operational follow-up.
- `Resource owner`: remediates findings within the owned application or resource scope.

## System Context
```mermaid
flowchart LR
    architect[Solution architect] --> ui[Angular UI]
    engineer[EDAV engineer] --> ui[Angular UI]
    owner[Resource owner] --> ui
    ui --> api[FastAPI API]
    api --> cosmos[(Cosmos DB)]
    api --> identity[Managed identity + app roles]
    api --> job[Daily scan job]
    job --> arg[Azure Resource Graph]
    job --> arm[ARM validation]
    job --> alerts[Azure alerts and health]
    job --> cosmos
    identity --> arg
    identity --> arm
    identity --> alerts
    identity --> cosmos
```

## Runtime Topology
- One shared container image builds the Angular app and the Python backend.
- `edav-resource-monitor-api` is the long-running FastAPI service that serves REST endpoints and, when static assets are mounted, the web application shell.
- `edav-resource-monitor-job` is the scheduled daily scan worker that runs the same business services and monitoring checks as the API path.
- Azure hosting, registry, Cosmos DB, identities, RBAC, and centralized logging are provisioned outside this repository.

## Runtime Flow
1. A solution architect defines the monitored subscriptions, resource groups, and check-profile boundaries.
2. EDAV engineers and resource owners use the Angular UI to view summary, dashboard, findings, runs, scope, and suppressions data.
3. The FastAPI API reads and writes scope, checks, suppressions, runs, active findings, and finding events in Cosmos DB.
4. The daily job loads enabled subscriptions, resource groups, check definitions, and active suppressions from Cosmos DB.
5. The orchestrator executes the registered monitoring checks against the in-scope Azure resources.
6. Check handlers query Azure Resource Graph first, use ARM validation where a point lookup is needed, and read Azure alerts or health signals when the rule depends on monitoring state.
7. Findings are deduplicated by stable keys, enriched with evidence, matched against suppressions or exceptions, and persisted back to Cosmos DB.
8. Findings not observed during a successful check run are closed as fixed or marked out of scope based on current scope configuration.
9. The API surfaces the latest state to EDAV engineers and resource owners for triage and remediation.

## Application Layers
- `api/`: route handlers, schemas, auth dependencies, and HTTP composition.
- `application/`: dashboard, context, findings, and run services that orchestrate repository access.
- `domain/`: enums and models for runs, findings, checks, scope, and suppressions.
- `infrastructure/`: Cosmos repository implementations plus Azure identity, Resource Graph, ARM, and Azure Monitor clients.
- `monitoring/`: check registry, check implementations, check context, and the main monitoring orchestrator.

## External Interfaces
- REST API under `/api/v1` for health, auth context, dashboard summaries, scope management, runs, findings, checks, and suppressions.
- Scheduled job entrypoint: `python -m app.jobs.daily_scan`.
- API entrypoint: `uvicorn app.main:app --host 0.0.0.0 --port 8000`.
- Cosmos DB containers:
  - `config`
  - `runs`
  - `active_findings`
  - `finding_events`
- Azure data sources:
  - Azure Resource Graph
  - Azure Resource Manager point validation
  - Azure Monitor alerts
  - Azure service health and resource health events

## Data Model
- `config` stores subscriptions, resource groups, check definitions, check profiles, and suppressions.
- `runs` stores one document per scan execution, including check-level status and finding counts.
- `active_findings` stores the live operational state used by the dashboard and drill-down views.
- `finding_events` stores immutable observation history for auditability and troubleshooting.

## Implemented Broad v1 Signal Coverage
The current codebase supports these signal families as first-class v1 inputs:
- Private connectivity issues:
  - `disconnected_private_endpoints`
- Cost and utilization signals:
  - `unattached_managed_disks`
  - `deallocated_virtual_machines`
- Public exposure and security posture:
  - `public_network_enabled_resources`
- Orphaned resource hygiene:
  - `orphaned_network_security_groups`
- Operational monitoring and incident visibility:
  - `critical_alerts_v1`

These checks position the product as a broad resource-monitoring platform rather than a single-use connectivity monitor.

## Findings And Evidence Model
- Each check emits normalized findings with a stable `finding_key`, summary text, severity, portal URL, and evidence payload.
- Evidence records the query source and structured fields so the UI can show why a resource was flagged.
- Suppressions and exceptions are applied during persistence, not in the check query layer.
- Re-observed findings update the existing record and append an event rather than creating duplicates.
- Findings missing from a successful scan are transitioned to `closed` or `out_of_scope` based on current monitored scope.

## Scoring Inputs
The monitoring pipeline collects the inputs needed by the score pack:
- severity
- public exposure indicators
- orphaned-resource likelihood
- cost-impact signals
- persistence over time
- operational criticality

Those inputs should be interpreted through the weighting model defined in `docs/plan/score-pack.md`.

## Security And Access
- Frontend auth uses Azure AD and MSAL in production.
- FastAPI validates bearer tokens and enforces app roles.
- Managed identity is the expected access path for Azure Resource Graph, ARM, Azure Monitor, and Cosmos DB.
- Required Azure roles on monitored subscriptions:
  - `Reader`
  - `Monitoring Reader`
- Expected app roles:
  - `Monitor.Reader`
  - `Monitor.Operator`
  - `Monitor.Admin`

## Deployment Boundary
- This repository is not the authoritative source for Azure infrastructure provisioning.
- Required Azure resources include API hosting, scheduled job execution, container registry, Cosmos DB, managed identity, RBAC, and centralized logging.
- Those dependencies must be created through the Azure portal or external Terraform and injected through environment variables and deployment-time configuration.

## Observability
- Structured application logs include run context for scan correlation.
- Centralized logging should receive API and job telemetry.
- Baseline alerts should cover:
  - API availability
  - job failure
  - stale successful run age
  - authentication or data-access failures that block scan completion

## Related Documents
- `docs/plan/initiative-proposal.md`
- `docs/plan/implementation-plan.md`
- `docs/plan/user-stories-and-task-backlog.md`
- `docs/plan/score-pack.md`
