# Infrastructure Boundary

This repository does not provision Azure resources.

Required platform resources for EDAV Monitor must be created outside this repo, either:
- manually in the Azure portal, or
- through Terraform maintained in the appropriate infrastructure repository.

This application expects externally provisioned dependencies for:
- container hosting for the FastAPI API
- scheduled execution for the daily scan job
- container registry
- Cosmos DB account and database `edav-monitor-db`
- Cosmos containers `config`, `runs`, `active_findings`, and `finding_events`
- managed identity and Azure RBAC
- centralized logging

Keep this directory only for non-authoritative infrastructure notes or handoff artifacts. Do not add deployable Bicep templates here unless the provisioning strategy changes.
