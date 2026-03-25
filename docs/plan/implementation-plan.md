# EDAV Monitor Agent Implementation Plan

## Summary
Build a greenfield monitoring app for EDAV Azure resources. The current implementation scope is daily monitoring for disconnected private endpoints only, with findings stored in Cosmos DB and surfaced in an Angular dashboard. Additional checks will be added after the private endpoint workflow is validated.

## Build Order
1. Scaffold the repo structure and shared conventions.
2. Implement the FastAPI backend, Cosmos persistence, and Azure query clients.
3. Implement the Angular 19 UI with authenticated routes and monitoring views.
4. Add the scheduled Container Apps Job path and shared container image.
5. Add deployment contract documentation, runtime configuration, and smoke-test wiring for externally provisioned infrastructure.

## Public Interfaces
- API prefix: `/api/v1`
- Main endpoints: health, auth me, dashboard summary/trends, subscriptions, resource groups, checks, runs, findings, suppressions
- Frontend routes: dashboard, findings, finding detail, runs, scope management, suppressions, auth callback
- Scheduled execution: daily Container Apps Job running the same application services as the API

## Core Decisions
- Use Azure Resource Graph first for discovery.
- Use ARM only as a validator/enricher after a candidate is found.
- Use managed identity for Azure access and Cosmos DB access.
- Keep v1 notifications dashboard-only.
- Treat the workbook as a visual reference, not a required exact clone.

## Data Model
- `config` stores monitored subscriptions, resource groups, check definitions, profiles, and suppressions.
- `runs` stores one record per scan execution.
- `active_findings` stores the current operational view and resolved-item TTL state.
- `finding_events` stores append-only audit history for each observation.

## Check Scope
- `disconnected_private_endpoints`

## Test Plan
- Backend unit tests for check handlers, dedupe, suppression, and state transitions.
- Backend integration tests for orchestration with mocked Azure and Cosmos dependencies.
- Frontend tests for route guards, dashboard rendering, filtering, and drill-down.
- Deployment smoke test for `/health`, manual run trigger, and persisted findings.

## Assumptions
- Multi-subscription support is required on day one.
- The provided production subscription/resource group is the initial seeded scope.
- A workbook export is not currently available, so the UI should mirror workbook-style monitoring rather than replicate it exactly.
- Azure resources for hosting, scheduling, registry, logging, and Cosmos are provisioned outside this repo through the portal or Terraform.
