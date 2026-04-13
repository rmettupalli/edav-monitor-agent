# EDAV Resource Monitor Score Pack

## Summary
This document defines two scoring models for EDAV Resource Monitor:
- an operational scorecard for findings, resources, and monitored scope
- a delivery planning scorecard for backlog prioritization and release sequencing

No code API changes are required for this documentation pass. The score models interpret existing findings, runs, scope, and check metadata.
The score pack supports both engineering prioritization and the management-level value framing captured in `docs/plan/initiative-proposal.md`.

## Operational Resource Scorecard
### Purpose
Use a weighted multi-factor score to prioritize which findings and resources should be investigated first across the EDAV Azure estate.

### Factor Weights
Each factor is scored on a `0-5` scale and weighted to a 100-point total.

| Factor | Weight | Meaning |
| --- | ---: | --- |
| Severity | 25 | How serious the issue is if left unresolved |
| Public exposure | 20 | Whether the resource is internet reachable or publicly accessible |
| Orphaned-resource likelihood | 15 | Whether the resource appears unattached, unused, or ownerless |
| Cost impact | 20 | Estimated waste or optimization opportunity if the issue persists |
| Persistence and age | 10 | How long the issue has been observed without closure |
| Operational criticality | 10 | Importance of the resource or workload to EDAV operations |

### Default Factor Scales
#### Severity
| Value | Meaning |
| --- | --- |
| 5 | Critical |
| 4 | High |
| 3 | Medium |
| 2 | Low |
| 1 | Informational |
| 0 | Not set or suppressed from scoring |

#### Public exposure
| Value | Meaning |
| --- | --- |
| 5 | Direct public endpoint with sensitive or broad-access posture |
| 4 | Public endpoint with partial controls |
| 3 | Potential exposure requiring validation |
| 2 | Indirect exposure pattern |
| 1 | Minimal exposure concern |
| 0 | No public exposure signal |

#### Orphaned-resource likelihood
| Value | Meaning |
| --- | --- |
| 5 | Clearly unattached or unused resource with no active dependency |
| 4 | Strong orphaning pattern with minor uncertainty |
| 3 | Partial orphaning indicators |
| 2 | Weak orphaning indicators |
| 1 | Low-confidence orphaning pattern |
| 0 | Not an orphaning-related signal |

#### Cost impact
| Value | Meaning |
| --- | --- |
| 5 | Likely material monthly waste or a strong optimization opportunity |
| 4 | Meaningful recurring cost or utilization issue |
| 3 | Moderate cost impact |
| 2 | Small but recurring cost impact |
| 1 | Minor optimization opportunity |
| 0 | No cost implication identified |

#### Persistence and age
| Value | Meaning |
| --- | --- |
| 5 | Observed for more than 30 days |
| 4 | Observed for 15 to 30 days |
| 3 | Observed for 8 to 14 days |
| 2 | Observed for 3 to 7 days |
| 1 | Observed for 1 to 2 days |
| 0 | First observation |

#### Operational criticality
| Value | Meaning |
| --- | --- |
| 5 | Critical production or shared-platform dependency |
| 4 | High-value business or shared-service dependency |
| 3 | Important but not mission-critical workload |
| 2 | Non-production or limited-impact resource |
| 1 | Disposable or low-value resource |
| 0 | Criticality unknown |

### Finding Score Formula
Use this normalized 100-point formula:

`finding_score = ((severity * 25) + (public_exposure * 20) + (orphan_likelihood * 15) + (cost_impact * 20) + (persistence * 10) + (operational_criticality * 10)) / 5`

### Resource And Scope Roll-Up
- `resource_score`: highest active finding score on the resource plus `20%` of the average of the remaining active finding scores on that resource, capped at `100`.
- `resource_group_score`: average of the top five active resource scores in the resource group.
- `subscription_score`: average of the top ten active resource scores in the subscription.
- `tenant_score`: weighted average of subscription scores by active finding count.

### Priority Bands
| Score | Priority | Default action |
| --- | --- | --- |
| 80-100 | Immediate | EDAV engineer triage same day and owner engagement |
| 60-79 | High | Add to current remediation queue |
| 40-59 | Planned | Track in next cleanup cycle |
| 20-39 | Watch | Monitor for persistence or scope growth |
| 0-19 | Low | Keep visible but do not prioritize |

### Operational Notes
- Suppressed or exempted findings remain traceable but should not raise the active resource or scope score.
- Closed findings contribute to trend reporting, not to active scoring.
- Critical alerts and public exposure findings should usually score higher because severity and public-exposure factors both contribute.

## Delivery Planning Scorecard
### Purpose
Use a transparent weighted score to prioritize backlog epics, major stories, and release candidates.

### Factor Weights
Score each factor on a `1-5` scale.

| Factor | Weight | Higher score means |
| --- | ---: | --- |
| Business value | 30 | More value to EDAV operations or remediation outcomes |
| Engineering effort | 20 | Lower effort after inversion in the formula |
| Implementation risk | 15 | Lower risk after inversion in the formula |
| Dependency complexity | 15 | Lower dependency burden after inversion in the formula |
| Operational readiness impact | 20 | Stronger improvement to supportability or production confidence |

### Delivery Score Formula
Convert effort, risk, and dependency complexity into favorable values with inversion:

`delivery_score = ((business_value * 30) + ((6 - engineering_effort) * 20) + ((6 - implementation_risk) * 15) + ((6 - dependency_complexity) * 15) + (operational_readiness_impact * 20)) / 5`

### Planning Bands
| Score | Interpretation |
| --- | --- |
| 80-100 | Prioritize in the next delivery window |
| 60-79 | Important but sequence after top-tier work |
| 40-59 | Valuable backlog item with notable constraints |
| 20-39 | Defer unless dependencies or risks improve |

### Planning-Level Epic Scores
| Epic | Delivery score | Rationale |
| --- | ---: | --- |
| Scope and configuration management | 86 | Foundational for all scanning and triage workflows |
| Daily scan orchestration and scheduling | 88 | Core service behavior and operational freshness |
| Signal detection and evidence collection | 84 | Delivers the primary business value of the product |
| Findings lifecycle and suppressions | 82 | Required to reduce noise and support trust in the results |
| Dashboard, runs, and drill-down UX | 74 | Important once reliable data exists |
| Resource-owner remediation workflow | 72 | Depends on actionable findings and stable drill-down flows |
| Scoring and prioritization | 68 | Valuable after core detection and triage data is stable |
| Security, auditability, and operational readiness | 80 | High operational importance and release-readiness value |

## Review Checklist
- The operational score can be reproduced from documented factors without hidden assumptions.
- The delivery score explains why one backlog area should be built before another.
- The score pack uses the same Solution architect, EDAV engineer, and resource-owner language as the architecture and backlog docs.

## Related Documents
- `docs/plan/initiative-proposal.md`
- `docs/plan/architecture.md`
- `docs/plan/user-stories-and-task-backlog.md`
