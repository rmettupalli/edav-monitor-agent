# EDAV Resource Monitor Initiative Proposal

## Executive Summary
EDAV Resource Monitor is a proposed operational monitoring application for the EDAV Azure estate. Its purpose is to scan EDAV-managed Azure resources on a daily cadence, identify actionable optimization and risk signals, and present those findings in a single management and engineering workflow.

The initiative is intended to reduce unnecessary cloud spend, improve resource hygiene, surface risky public exposure, and give EDAV teams a repeatable way to detect orphaned or under-managed Azure resources. The result is a more disciplined, visible, and auditable cloud operating model for EDAV.

## Business Need
EDAV currently needs a more consistent way to answer questions such as:
- Which Azure resources are generating avoidable cost?
- Which resources appear orphaned or underutilized?
- Which resources are still publicly exposed when they should not be?
- Which operational issues are active, recurring, or unresolved across the monitored estate?

Without a dedicated monitoring workflow, these questions are often answered through manual review, ad hoc Azure portal checks, or fragmented dashboards. That creates three management problems:
- cost reduction opportunities are discovered late
- ownership and remediation are harder to coordinate
- operational visibility depends too heavily on individual effort

## Proposed Solution
Build EDAV Resource Monitor as a daily monitoring service and dashboard for EDAV Azure resources.

At a high level, the application will:
- scan monitored subscriptions and resource groups once per day
- detect broad v1 signals across cost, optimization, orphaned resources, public exposure, and operational health
- store findings, evidence, and run history for review and auditability
- present the results through a web application and API for Solution architects, EDAV engineers, and resource owners
- prioritize findings through a transparent score model so the most important work is addressed first

## Scope Of Work
### In scope for broad v1
- Daily scheduled scan of monitored EDAV Azure scope
- Configuration of monitored subscriptions, resource groups, and check profiles
- Findings lifecycle management, including active findings, closures, suppressions, and exemptions
- Dashboard, findings, run history, and scope-management views
- Evidence capture for each finding so remediation is explainable
- Prioritization model for findings and backlog work
- Externalized deployment model using existing Azure platform services

### Broad v1 signal families
- Private endpoint connection issues
- Unattached managed disks
- Public network enabled resources
- Deallocated virtual machines
- Orphaned network security groups
- Critical alerts plus health-oriented monitoring inputs

### Out of scope for this initiative phase
- Full infrastructure provisioning from this repository
- Automated remediation of Azure resources
- Enterprise-wide notification workflows beyond the dashboard and run history experience
- Deep financial forecasting or chargeback features
- Custom executive reporting beyond the operational score and dashboard views

## Expected Value To Management
| Value area | Expected outcome |
| --- | --- |
| Cost control | Earlier detection of idle, unattached, or underutilized resources |
| Risk reduction | Better visibility into public exposure and unresolved health or alert conditions |
| Governance | Documented monitored scope and consistent evidence for why a resource was flagged |
| Operational efficiency | Less manual review and faster triage through one shared workflow |
| Accountability | Clearer handoff between Solution architects, EDAV engineers, and resource owners |

## High-Level Design
EDAV Resource Monitor uses a straightforward two-workload design:
- a web and API workload for interactive use
- a scheduled workload for the daily scan

The daily scan reads the approved EDAV Azure scope, queries Azure for resource state and monitoring signals, writes findings and run history to Cosmos DB, and makes those results available in the web application. A shared score model is then used to prioritize the most important findings.

### Operating model
- `Solution architect`
  - defines the monitored subscriptions, resource groups, and check-profile boundaries
- `EDAV engineer`
  - monitors the daily run, triages findings, manages suppressions, and tracks operational follow-up
- `Resource owner`
  - reviews evidence and remediates findings within the owned application or Azure scope

### Design principles
- Azure Resource Graph first for broad discovery
- Targeted ARM validation only where more detail is required
- Shared application image for both API and scheduled scan paths
- Cosmos DB as the system of record for scope, runs, findings, and audit history
- Managed identity and RBAC for secure Azure access
- External platform provisioning to align with current Azure governance practices

## Technology Stack
| Area | Technology |
| --- | --- |
| Frontend | Angular 19 |
| Backend API | FastAPI on Python |
| Scheduled execution | Python job entrypoint using the same application services |
| Data store | Azure Cosmos DB |
| Azure query sources | Azure Resource Graph, Azure Resource Manager, Azure Monitor alerts and health inputs |
| Authentication | Microsoft Entra ID with app roles |
| Runtime identity | Managed identity |
| Packaging | Shared Docker image |
| Hosting model | Externally provisioned Azure container runtime and scheduled job runtime |

## Delivery Approach
The initiative can be delivered as a broad v1 in phased execution:

1. Establish scope management, data model, and runtime contract.
2. Stabilize the daily scan orchestration and broad v1 signal catalog.
3. Deliver the dashboard, findings, run history, and suppression workflows.
4. Apply the operational scoring model and refine prioritization.
5. Expand signal depth and reporting after the broad v1 operating model is proven.

This approach allows EDAV to deliver value quickly while still building toward a more mature cloud monitoring capability.

## Dependencies And Assumptions
- Azure hosting, scheduling, registry, logging, and Cosmos DB resources are provisioned outside this repository.
- Managed identity and required Azure RBAC will be available for monitored subscriptions.
- EDAV will define and maintain the initial monitored scope.
- The dashboard will be the primary operational interface for v1.
- Existing Azure governance and approval processes remain in place for remediation actions.

## Risks And Mitigations
| Risk | Mitigation |
| --- | --- |
| Incomplete monitored scope reduces value | Make scope definition an explicit Solution architect responsibility |
| Too many low-value findings create noise | Use scoring, suppressions, and profile-based scope control |
| External Azure dependencies delay rollout | Keep provisioning external but document the runtime contract clearly |
| Users do not trust findings | Preserve evidence, run history, and immutable finding events |
| Product scope drifts into a generic portal clone | Keep broad v1 focused on actionable monitoring and prioritization |

## Success Measures
- Daily scans complete successfully against the approved EDAV scope
- Management receives a clearer view of optimization and risk signals in the Azure estate
- EDAV engineers can triage findings without manual cross-checking in multiple tools
- Resource owners can understand and act on findings with minimal additional investigation
- The application demonstrates measurable visibility into cost, orphaned-resource, public-exposure, and operational-health issues

## Recommendation
Approve EDAV Resource Monitor as a focused cloud-operations initiative for the EDAV Azure estate. The initiative is scoped to deliver management visibility, engineering workflow improvement, and measurable optimization value without requiring a large custom platform build or a new infrastructure provisioning model.

## Related Documents
- `docs/plan/architecture.md`
- `docs/plan/architecture.drawio`
- `docs/plan/implementation-plan.md`
- `docs/plan/deployment-instructions.md`
- `docs/plan/runbook.md`
- `docs/plan/user-stories-and-task-backlog.md`
- `docs/plan/score-pack.md`
