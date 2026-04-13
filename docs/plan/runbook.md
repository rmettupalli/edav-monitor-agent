# EDAV Resource Monitor Runbook

This runbook operationalizes the deployment and support model described in `docs/plan/initiative-proposal.md` and `docs/plan/architecture.md`.

## Deploy
Primary deployment guide: `docs/plan/deployment-instructions.md`

1. Build the shared application image.
2. Push the image to the externally provisioned container registry.
3. Provision or update the required Azure runtime resources through the Azure portal or external Terraform, not from this repository.
4. Configure the API and daily scan job to use the same image with different startup commands.
5. Provide environment variables, managed identity access, and Cosmos DB container names.
6. Validate `/health`, then trigger a manual non-production run and inspect persisted run data.

## Configure Scope
- Solution architects own the monitored scope definition for subscriptions, resource groups, and profile boundaries.
- Seed the production subscription `1071a2c5-75b6-4059-be02-682d40890dde`.
- Seed the resource group `ocio-dav-prd`.
- Add or disable subscriptions and resource groups through the `config` container.
- Enable or disable checks through check definition or profile documents rather than code changes.
- Use suppressions or exceptions for known acceptable findings instead of changing the rule logic.

## Required Azure Dependencies
- A container hosting target for the FastAPI service.
- A scheduled execution target for the daily scan job.
- A Cosmos DB account with database `edav-monitor-db`.
- Cosmos containers `config`, `runs`, `active_findings`, and `finding_events`.
- A container registry that stores the application image.
- Managed identities with `Reader` and `Monitoring Reader` on monitored subscriptions plus Cosmos data-plane access.
- Centralized logging for API and job execution.

## Daily Operation
- The scheduled job runs once per day.
- The job should acquire a run lock before scanning and release it after completion.
- A successful run updates `runs`, `active_findings`, and `finding_events`.
- After each scan, the orchestrator snapshots the inventory summary to the `config` container (`doc_type: inventory_snapshot`). The dashboard reads from this snapshot instead of issuing live Azure Resource Graph queries, which significantly reduces page-load time. The live query path remains as a fallback when no snapshot exists.
- EDAV engineers use the dashboard and runs views to confirm scan freshness, broad posture, and failing checks.
- Resource owners use findings and drill-down evidence to validate remediation actions.

## Broad v1 Signal Families
- Private endpoint connection issues.
- Unattached managed disks.
- Public network enabled resources.
- Deallocated virtual machines.
- Orphaned network security groups.
- Critical alerts plus service or resource health issues.

## Troubleshoot
- If the job fails, inspect the job runtime logs and the latest `runs` document.
- If findings look stale, verify the last successful run time, check-level failures, and any lingering run lock.
- If Azure queries return no data, verify managed identity permissions on the monitored subscriptions.
- If the UI is empty, confirm scope documents exist and the API can reach Cosmos.
- If the score output looks wrong, inspect the finding evidence payload and the weighting assumptions in `docs/plan/score-pack.md`.

## Recover
- Re-run the job manually after fixing permissions, query failures, or scope issues.
- Resolve, suppress, or exempt findings when the issue is understood and approved.
- Keep closed findings visible in history so EDAV engineers can trace remediation over time.
- Use the dashboard and run history as the operational source of truth until external notifications are added.

## Related Documents
- `docs/plan/initiative-proposal.md`
- `docs/plan/architecture.md`
- `docs/plan/deployment-instructions.md`
