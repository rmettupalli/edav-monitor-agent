export type Severity = 'critical' | 'high' | 'medium' | 'low' | 'info';
export type FindingStatus = 'open' | 'exempted' | 'out_of_scope' | 'closed';
export type RunStatus = 'queued' | 'running' | 'completed' | 'partial' | 'failed';
export type CheckCode =
  | 'disconnected_private_endpoints'
  | 'unattached_managed_disks'
  | 'public_network_enabled_resources'
  | 'deallocated_virtual_machines'
  | 'orphaned_network_security_groups'
  | 'critical_alerts_v1';

export interface SubscriptionTarget {
  id: string;
  tenantId: string;
  subscriptionId: string;
  displayName: string;
  enabled: boolean;
  managementGroupId?: string | null;
  defaultRegion?: string | null;
  tags?: Record<string, string>;
  resourceGroupMode: 'allow_list' | 'all';
  resourceGroupIds: string[];
  checkProfileId?: string | null;
  createdAt?: string;
  updatedAt?: string;
}

export interface ResourceGroupTarget {
  id: string;
  tenantId: string;
  subscriptionId: string;
  resourceGroupName: string;
  resourceGroupId: string;
  enabled: boolean;
  inheritChecks: boolean;
  overrideChecks: string[];
  tags?: Record<string, string>;
  updatedAt?: string;
}

export interface AzureResourceGroupDiscoveryItem {
  name: string;
  id: string;
  location?: string | null;
  tags?: Record<string, string>;
}

export interface CheckDefinition {
  id: string;
  tenantId: string;
  checkCode: CheckCode | string;
  category: string;
  sourceType: 'resource_graph' | 'alerts' | 'arm';
  defaultSeverity: Severity;
  enabledByDefault: boolean;
  queryScope: 'subscription_or_rg' | 'subscription' | 'tenant';
  parameters: Record<string, unknown>;
  dedupeFields: string[];
  ownerTeam?: string | null;
  updatedAt?: string;
}

export interface CheckProfile {
  id: string;
  tenantId: string;
  name: string;
  enabledChecks: string[];
  severityOverrides: Record<string, Severity>;
  parameters: Record<string, Record<string, unknown>>;
  updatedAt?: string;
}

export interface SuppressionRule {
  id: string;
  tenantId: string;
  ruleType: 'suppression' | 'exception';
  scopeType: 'resource' | 'resource_group' | 'subscription' | 'tenant';
  subscriptionId?: string | null;
  resourceGroupName?: string | null;
  resourceId?: string | null;
  resourceType?: string | null;
  checkCode: string;
  reason: string;
  expiresAt?: string | null;
  createdBy: string;
  createdAt?: string;
  updatedAt?: string;
}

export interface FindingAcknowledgement {
  isAcknowledged: boolean;
  acknowledgedBy: string | null;
  acknowledgedAt: string | null;
  note: string | null;
}

export interface FindingSuppression {
  isSuppressed: boolean;
  ruleId: string | null;
}

export interface FindingException {
  isExempted: boolean;
  ruleId: string | null;
  message: string | null;
}

export interface Finding {
  id: string;
  tenantId: string;
  findingKey: string;
  status: FindingStatus;
  severity: Severity;
  checkCode: string;
  category: string;
  subscriptionId: string;
  subscriptionName: string;
  resourceGroupName: string;
  resourceId: string;
  resourceType: string;
  resourceName: string;
  problemDiscriminator: string;
  title: string;
  summary: string;
  firstSeenAt: string;
  lastSeenAt: string;
  lastRunId: string;
  occurrenceCount: number;
  suppression: FindingSuppression;
  exception: FindingException;
  acknowledgement: FindingAcknowledgement;
  evidence: {
    querySource: string;
    fields: Record<string, unknown>;
  };
  portalUrl: string;
  updatedAt: string;
  resolvedAt?: string | null;
  closureReason?: 'fixed' | 'out_of_scope' | 'manual' | null;
}

export interface FindingEvent {
  id: string;
  tenantId: string;
  runId: string;
  findingKey: string;
  eventType: 'new' | 'observed' | 'acknowledged' | 'suppressed' | 'exempted' | 'out_of_scope' | 'resolved' | 'closed';
  statusAfterEvent: FindingStatus;
  severity: Severity;
  checkCode: string;
  subscriptionId: string;
  resourceGroupName: string;
  resourceId: string;
  observedAt: string;
  evidence: Record<string, unknown>;
}

export interface RunCheckResult {
  checkCode: string;
  status: RunStatus;
  findingCount: number;
  durationMs: number;
}

export interface MonitorRun {
  id: string;
  tenantId: string;
  runId: string;
  triggerType: 'schedule' | 'manual';
  startedAt: string;
  completedAt?: string | null;
  status: RunStatus;
  scopeCounts: {
    subscriptionsScanned: number;
    resourceGroupsScanned: number;
    resourcesEvaluated: number;
  };
  findingCounts: {
    open: number;
    new: number;
    exempted: number;
    outOfScope?: number;
    closed: number;
    critical: number;
    high: number;
    medium?: number;
    low?: number;
    info?: number;
  };
  checkResults: RunCheckResult[];
  errors: string[];
  notes?: string | null;
}

export interface DashboardTrendPoint {
  date: string;
  openFindings: number;
  newFindings: number;
  closedFindings: number;
  criticalFindings: number;
}

export interface DashboardSummary {
  tenantId: string;
  totalSubscriptions: number;
  totalResourceGroups: number;
  openFindings: number;
  exemptedFindings: number;
  outOfScopeFindings?: number;
  closedFindings: number;
  criticalFindings: number;
  highFindings: number;
  lastRun: MonitorRun | null;
  nextRunAt: string | null;
}

export interface InventorySubscriptionCount {
  subscriptionId: string;
  subscriptionName: string;
  totalResources: number;
}

export interface InventoryResourceTypeCount {
  categoryKey: string;
  label: string;
  totalResources: number;
}

export interface InventorySummary {
  tenantId: string;
  totalResources: number;
  totalSubscriptions: number;
  totalResourceGroups: number;
  generatedAt: string;
  errorMessage?: string | null;
  subscriptions: InventorySubscriptionCount[];
  resourceTypes: InventoryResourceTypeCount[];
}

export interface FindingGroupSummary {
  checkCode: string;
  label: string;
  count: number;
}

export interface FindingsFilter {
  status?: FindingStatus | 'all';
  severity?: Severity | 'all';
  checkCode?: string | 'all';
  subscriptionId?: string | 'all';
  resourceGroupName?: string | 'all';
  days?: number;
}

export interface ScopeFilter {
  subscriptionId?: string | 'all';
}
