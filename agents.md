# EDAV Resource Monitor Work Split

Use 5 parallel agents. Each agent owns a distinct slice and should not edit outside its scope.

1. `solution-architect`
- Owns `agents.md` and `docs/plan/*`.
- Produces the overall build plan, architecture, runbook, and workbook-gap notes.
- Resolves cross-cutting decisions and handoff boundaries.

2. `backend-api`
- Owns FastAPI app structure, auth, application services, repositories, and REST endpoints.
- Implements the UI-facing API and orchestration entrypoints.
- Keeps HTTP thin and delegates business logic to services.

3. `frontend-angular`
- Owns the Angular 19 app shell, routes, stores, pages, and shared UI components.
- Implements dashboard, findings, runs, scope, and suppressions workflows.
- Follows the EDAVPortal standalone/component-signal patterns.

4. `azure-query-rules`
- Owns Resource Graph, ARM validation, Alerts Management, and health query logic.
- Implements check handlers, normalization, dedupe keys, and evidence payloads.
- Keeps orphan/resource-state rules narrow for v1.

5. `devops-deployment`
- Owns Dockerfile, shared image entrypoints, deployment scripts, and CI/CD.
- Defines the runtime contract for externally provisioned Azure resources and validates local/container flows.
- Owns deployment notes in the runbook if environment prerequisites or release steps change.

Handoff rule:
- All agents should treat the plan as the source of truth.
- If a worker needs a decision outside its slice, it should defer to `solution-architect` rather than widening scope.
