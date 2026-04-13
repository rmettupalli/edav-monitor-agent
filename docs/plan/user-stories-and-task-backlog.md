# EDAV Resource Monitor — User Stories And Task Backlog

All stories are written from the EDAV engineer persona. Stories are sequenced across the full lifecycle: planning, architecture, development, deployment, testing, and production release.

---

## US-01: Planning, Requirements, And Architecture

As an EDAV engineer, I want the initiative scope, architecture, and delivery plan documented and approved so the team has a clear blueprint before development begins.

### Acceptance Criteria
- Initiative proposal, architecture diagram, and implementation plan are reviewed and baselined.
- Data model, API contracts, and check catalog are defined.
- Deployment model (shared image, Container App + scheduled job) is agreed upon.
- Score pack and prioritization framework are documented.

### Tasks
1. Draft and finalize the initiative proposal with business justification and success criteria.
2. Create the architecture diagram covering API, job, Cosmos DB, Azure clients, and Angular SPA.
3. Define the data model: Cosmos containers, partition keys, and document schemas.
4. Document API route contracts, request/response shapes, and role requirements.
5. Define the broad v1 check catalog (6 signals) with categories, severities, and evidence fields.
6. Document the score pack with operational and delivery scoring formulas.

---

## US-02: Backend API And Signal Detection Development

As an EDAV engineer, I want the FastAPI backend, Azure query layer, and monitoring orchestrator developed so the system can scan resources and persist findings.

### Acceptance Criteria
- FastAPI app serves health, scope, runs, findings, suppressions, and dashboard endpoints.
- Six broad v1 checks query Azure Resource Graph, ARM, and Monitor APIs.
- Orchestrator executes checks, deduplicates findings, and writes results to Cosmos DB.
- Run lifecycle tracks start, per-check results, errors, and completion status.

### Tasks
1. Implement FastAPI app with route modules for health, auth, scope, runs, findings, suppressions, and dashboard.
2. Build Azure clients for Resource Graph, Resource Manager, and Monitor alert queries.
3. Implement six check handlers: private endpoints, unattached disks, public resources, deallocated VMs, orphaned NSGs, critical alerts.
4. Build the monitoring orchestrator with run locking, check execution, finding dedupe, and suppression matching.
5. Implement Cosmos DB repository layer with async client and managed identity support.
6. Write unit and integration tests for orchestrator, services, and API routes.

---

## US-03: Frontend Dashboard And UX Development

As an EDAV engineer, I want the Angular dashboard, findings views, and run history built so engineers and resource owners can triage and act on monitoring results.

### Acceptance Criteria
- Dashboard shows open findings count, critical findings, monitored scope, and last run timing.
- Findings list supports filtering by severity, check, subscription, and status.
- Finding detail displays evidence, resource metadata, portal link, and event history.
- Run history shows trigger type, status, timing, and per-check counts.
- MSAL integration supports Azure AD login and role-based route guards.

### Tasks
1. Scaffold Angular 19 app shell with routes, layout, and Angular Material theming.
2. Build dashboard page with summary cards, trend chart, and findings-by-check grouping.
3. Build findings list page with filters, sorting, and drill-down to finding detail with event history.
4. Build runs list page showing trigger type, status, duration, and per-check results.
5. Build scope and suppressions management pages for subscription/RG onboarding and exception rules.
6. Integrate MSAL for Azure AD login, token interception, and role-based route guards.

---

## US-04: DEV Environment Deployment And Integration Testing

As an EDAV engineer, I want the application deployed to the DEV Container App with Cosmos DB connectivity and RBAC so I can validate the full system end-to-end.

### Acceptance Criteria
- Container image is built, pushed to ACR, and running in the DEV Container App.
- Managed identity has Cosmos Data Contributor, Reader, and Monitoring Reader roles.
- Cosmos config container is seeded with subscription targets, resource groups, and check definitions.
- Manual run completes successfully and findings appear in the dashboard.
- Custom domain resolves and serves the application over HTTPS.

### Tasks
1. Build and push the Docker image to `edavdevinfrastructure.azurecr.io/edav-monitor-agent:v1.0`.
2. Configure Container App ingress (port 8000, external, HTTPS) and set all environment variables.
3. Enable system-assigned managed identity and assign Cosmos DB Data Contributor role.
4. Assign Reader and Monitoring Reader roles on the DEV subscription to the managed identity.
5. Seed Cosmos config container with DEV subscription target, resource group, and check definitions.
6. Trigger a manual run, verify findings in Cosmos and dashboard, and validate custom domain access.

---

## US-05: Authentication, Authorization, And Security Hardening

As an EDAV engineer, I want Azure AD authentication enabled with role-based access control so only authorized users can access the application in production.

### Acceptance Criteria
- Azure AD app registration exists with roles: Reader, Operator, Admin.
- API scope is exposed, consented, and enforced on protected endpoints.
- Angular frontend authenticates via MSAL with the correct client ID and tenant.
- Unauthenticated requests return 401; role-restricted endpoints enforce correct roles.
- CORS is locked to known origins only.

### Tasks
1. Create Azure AD app registration with app roles and expose the API scope.
2. Add SPA redirect URIs for the Container Apps FQDN and custom domain.
3. Update `environment.production.ts` with the real client ID and rebuild the image.
4. Set `AUTH_ENABLED=true`, `AUTH_ISSUER`, and `AUTH_AUDIENCE` environment variables on the Container App.
5. Assign app roles to test users and validate end-to-end login and role enforcement.
6. Lock CORS origins to production domains and verify 401 for unauthenticated requests.

---

## US-06: Production Deployment, Scheduled Job, And Go-Live Validation

As an EDAV engineer, I want the daily scan job scheduled, production deployment validated, and documentation finalized so the system operates without manual intervention.

### Acceptance Criteria
- Container App Job runs the daily scan on a CRON schedule using the same image and identity.
- CI workflow passes backend tests, frontend build, and container build.
- Deployment instructions, runbook, and architecture docs reflect actual deployed configuration.
- Production subscription scope is seeded and first scheduled run completes successfully.
- Monitoring and alerting are configured for API availability and job failures.

### Tasks
1. Create a Container App Job with CRON schedule `0 6 * * *` and command `python -m app.jobs.daily_scan`.
2. Verify CI workflow passes: backend tests, frontend build, and Docker image build.
3. Seed production subscription and resource group targets in Cosmos config container.
4. Trigger the scheduled job and confirm run record and findings are written to Cosmos.
5. Update deployment instructions, runbook, and architecture docs with final configuration values.
6. Configure Azure Monitor alerts for API downtime, job failures, and stale scan detection.

## Related Documents
- `docs/plan/initiative-proposal.md`
- `docs/plan/implementation-plan.md`
- `docs/plan/architecture.md`
- `docs/plan/score-pack.md`
