# EDAV Resource Monitor Implementation Plan

## Summary
EDAV Resource Monitor is a broad v1 monitoring application for EDAV Azure resources. The implementation target is a daily scan workflow that detects cost, optimization, orphaned-resource, public-exposure, and operational health signals; persists the results in Cosmos DB; and exposes them through an authenticated Angular and FastAPI experience for solution architects, EDAV engineers, and resource owners.

This plan implements the business and management framing defined in `docs/plan/initiative-proposal.md` and translates that proposal into delivery work.

## Delivery Objectives
- Scan EDAV Azure resources once per day across the monitored scope.
- Persist findings, events, and run history with enough evidence for EDAV engineer triage and resource-owner remediation.
- Surface current posture and recent scan health through summary, dashboard, findings, runs, scope, and suppressions views.
- Prioritize work through a documented operational score model and a delivery planning score model.

## Build Order
1. Establish the core data model and repository contract for scope, checks, runs, findings, events, and suppressions.
2. Implement the Azure query layer and broad v1 check handlers using Resource Graph first, ARM validation second, and Azure alerts or health data when the signal requires it.
3. Implement orchestrated daily scan execution, dedupe, suppression handling, and stale-finding closure behavior.
4. Implement the Angular experience for Solution architect scope definition, EDAV engineer workflows, resource-owner drill-down, and run transparency.
5. Harden deployment, runtime configuration, logging, and local or container validation for externally provisioned Azure dependencies.
6. Expand scoring, prioritization, and reporting behavior without changing the core scan contract.

## Broad v1 Capability Bands
- Scope and configuration management for Solution architects across subscriptions, resource groups, check definitions, profiles, and suppressions.
- Signal detection for private connectivity, idle or cost-sensitive resources, public access posture, orphaned assets, and active alerts or health conditions.
- Findings lifecycle management with evidence, dedupe, acknowledgement, suppression, exemption, resolution, and out-of-scope transitions.
- Dashboard and drill-down experiences for EDAV engineers and resource owners.
- Deployment and operational readiness for a shared image, API service, and scheduled job topology.

## Public Interfaces
- API prefix: `/api/v1`
- Main endpoints:
  - health
  - auth me
  - dashboard summary and trends
  - subscriptions
  - resource groups
  - checks
  - runs
  - findings
  - suppressions
- Frontend routes:
  - summary
  - dashboard
  - findings
  - finding detail
  - runs
  - settings scope
  - settings suppressions
  - auth callback
- Scheduled execution:
  - daily job using the same application services and repositories as the API path

## Core Decisions
- Use Azure Resource Graph first for broad discovery and filtering.
- Use ARM as a targeted validator or enricher after a candidate resource is identified.
- Use Azure Monitor alerts plus service-health or resource-health data for operational-signal checks.
- Use managed identity for Azure access and Cosmos DB access in deployed environments.
- Keep infrastructure provisioning outside this repository.
- Treat the web UI as a monitoring workspace for Solution architects, EDAV engineers, and resource owners, not only as a workbook replacement.

## Data Model
- `config` stores monitored subscriptions, resource groups, check definitions, profiles, and suppressions.
- `runs` stores one record per scan execution and check-level execution state.
- `active_findings` stores the current open, exempted, and out-of-scope operational view plus closure metadata.
- `finding_events` stores append-only audit history for each observed change.

## Current Broad v1 Check Scope
- `disconnected_private_endpoints`
- `unattached_managed_disks`
- `public_network_enabled_resources`
- `deallocated_virtual_machines`
- `orphaned_network_security_groups`
- `critical_alerts_v1`

## Test Plan
- Backend unit tests for check handlers, evidence shaping, dedupe behavior, suppression matching, and state transitions.
- Backend integration tests for orchestration with mocked Azure and Cosmos dependencies.
- Frontend tests for route guards, dashboard rendering, filtering, runs visibility, and drill-down behavior.
- Deployment smoke tests for `/health`, manual run trigger, scheduled entrypoint startup, and persisted findings.
- Documentation review against the user stories and score pack so naming, scope, and personas stay consistent.

## Assumptions
- Multi-subscription support is required from the start.
- The provided production subscription and resource group remain the initial seeded scope.
- Notifications remain dashboard-first in v1; external notification channels can be layered later.
- Azure resources for hosting, scheduling, registry, logging, and Cosmos are provisioned outside this repo through the portal or Terraform.

## Related Documents
- `docs/plan/initiative-proposal.md`
- `docs/plan/architecture.md`
- `docs/plan/user-stories-and-task-backlog.md`
- `docs/plan/score-pack.md`
