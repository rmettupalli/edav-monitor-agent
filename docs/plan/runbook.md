# EDAV Monitor Agent Runbook

## Deploy
Primary deployment guide: `docs/plan/deployment-instructions.md`

1. Build the shared container image.
2. Push the image to the container registry that was provisioned outside this repo.
3. Provision or update the required Azure resources through the Azure portal or Terraform, not from this repository.
4. Configure the API and daily job to use the same image but different startup commands.
5. Provide the required environment variables, managed identity permissions, and Cosmos DB container names.
6. Validate `/health` and then trigger a manual non-prod run.

## Configure Scope
- Seed the production subscription `1071a2c5-75b6-4059-be02-682d40890dde`.
- Seed the resource group `ocio-dav-prd`.
- Add new subscriptions and resource groups through the `config` container.
- Enable or disable checks with check definition documents rather than code changes.

## Required Azure Dependencies
- A container hosting target for the FastAPI service.
- A scheduled execution target for the daily scan job.
- A Cosmos DB account with database `edav-monitor-db`.
- Cosmos containers `config`, `runs`, `active_findings`, and `finding_events`.
- A container registry that stores the built application image.
- Managed identities with `Reader` and `Monitoring Reader` on monitored subscriptions plus Cosmos data-plane access.
- Centralized logging for API and job execution.

## Daily Operation
- The scheduled job runs once per day.
- The job should acquire a lease or lock before scanning.
- A successful run updates `runs`, `active_findings`, and `finding_events`.
- The UI should show the latest run status and current findings without polling aggressively.

## Troubleshoot
- If the job fails, inspect ACA job logs and the latest `runs` document.
- If findings look stale, verify the job completed and that the lease was released.
- If Azure queries return no data, verify managed identity permissions on the monitored subscriptions.
- If the UI is empty, confirm Cosmos scope documents exist and the API can reach Cosmos.

## Recover
- Re-run the job manually after fixing permissions or query issues.
- Resolve or suppress findings in the UI when the issue is understood.
- Resolved findings should remain visible until TTL expiry.
- Keep notifications out of v1; use the dashboard and run history as the operational source of truth.
