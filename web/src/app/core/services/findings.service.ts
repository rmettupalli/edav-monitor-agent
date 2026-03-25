import { HttpClient } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { map, Observable } from 'rxjs';

import { ApiListResponse } from '@app/core/models/api.models';
import { Finding, FindingEvent, FindingsFilter } from '@app/core/models/monitoring.models';
import { BaseApiService } from '@app/core/services/base-api.service';

@Injectable({
  providedIn: 'root'
})
export class FindingsService extends BaseApiService {
  constructor(http: HttpClient) {
    super(http);
  }

  listFindings(filter: FindingsFilter = {}): Observable<ApiListResponse<Finding>> {
    return this.get<any>('/findings', {
      status: filter.status,
      severity: filter.severity,
      check_code: filter.checkCode,
      subscription_id: filter.subscriptionId,
      resource_group_name: filter.resourceGroupName
    }).pipe(
      map((response) => ({
        count: response.count ?? response.items?.length ?? 0,
        items: (response.items ?? []).map((item: any) => this.mapFinding(item))
      }))
    );
  }

  getFindingById(findingId: string): Observable<Finding> {
    return this.get<any>(`/findings/${findingId}`).pipe(map((item) => this.mapFinding(item)));
  }

  getFindingEvents(findingId: string): Observable<ApiListResponse<FindingEvent>> {
    return this.get<any>(`/findings/${findingId}/events`).pipe(
      map((response) => ({
        count: response.count ?? response.items?.length ?? 0,
        items: (response.items ?? []).map((item: any) => this.mapFindingEvent(item))
      }))
    );
  }

  private mapFinding(item: any): Finding {
    return {
      id: item.id,
      tenantId: item.tenantId ?? item.tenant_id,
      findingKey: item.findingKey ?? item.finding_key,
      status: item.status,
      severity: item.severity,
      checkCode: item.checkCode ?? item.check_code,
      category: item.category,
      subscriptionId: item.subscriptionId ?? item.subscription_id,
      subscriptionName: item.subscriptionName ?? item.subscription_name,
      resourceGroupName: item.resourceGroupName ?? item.resource_group_name,
      resourceId: item.resourceId ?? item.resource_id,
      resourceType: item.resourceType ?? item.resource_type,
      resourceName: item.resourceName ?? item.resource_name ?? item.name ?? item.resourceId ?? item.resource_id,
      problemDiscriminator: item.problemDiscriminator ?? item.problem_discriminator,
      title: item.title,
      summary: item.summary,
      firstSeenAt: item.firstSeenAt ?? item.first_seen_at,
      lastSeenAt: item.lastSeenAt ?? item.last_seen_at,
      lastRunId: item.lastRunId ?? item.last_run_id,
      occurrenceCount: item.occurrenceCount ?? item.occurrence_count ?? 0,
      suppression: {
        isSuppressed: item.suppression?.isSuppressed ?? item.suppression?.is_suppressed ?? false,
        ruleId: item.suppression?.ruleId ?? item.suppression?.rule_id ?? null,
      },
      exception: {
        isExempted: item.exception?.isExempted ?? item.exception?.is_exempted ?? false,
        ruleId: item.exception?.ruleId ?? item.exception?.rule_id ?? null,
        message: item.exception?.message ?? null,
      },
      acknowledgement: {
        isAcknowledged: item.acknowledgement?.isAcknowledged ?? item.acknowledgement?.is_acknowledged ?? false,
        acknowledgedBy: item.acknowledgement?.acknowledgedBy ?? item.acknowledgement?.acknowledged_by ?? null,
        acknowledgedAt: item.acknowledgement?.acknowledgedAt ?? item.acknowledgement?.acknowledged_at ?? null,
        note: item.acknowledgement?.note ?? null,
      },
      evidence: {
        querySource: item.evidence?.querySource ?? item.evidence?.query_source ?? '',
        fields: item.evidence?.fields ?? {},
      },
      portalUrl: item.portalUrl ?? item.portal_url,
      updatedAt: item.updatedAt ?? item.updated_at,
      resolvedAt: item.resolvedAt ?? item.resolved_at ?? null,
      closureReason: item.closureReason ?? item.closure_reason ?? null,
    };
  }

  private mapFindingEvent(item: any): FindingEvent {
    return {
      id: item.id,
      tenantId: item.tenantId ?? item.tenant_id,
      runId: item.runId ?? item.run_id,
      findingKey: item.findingKey ?? item.finding_key,
      eventType: item.eventType ?? item.event_type,
      statusAfterEvent: item.statusAfterEvent ?? item.status_after_event,
      severity: item.severity,
      checkCode: item.checkCode ?? item.check_code,
      subscriptionId: item.subscriptionId ?? item.subscription_id,
      resourceGroupName: item.resourceGroupName ?? item.resource_group_name,
      resourceId: item.resourceId ?? item.resource_id,
      observedAt: item.observedAt ?? item.observed_at,
      evidence: item.evidence ?? {},
    };
  }
}
