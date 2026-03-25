import { HttpClient } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { Observable } from 'rxjs';

import { ApiListResponse } from '@app/core/models/api.models';
import {
  AzureResourceGroupDiscoveryItem,
  CheckDefinition,
  CheckProfile,
  ResourceGroupTarget,
  SubscriptionTarget
} from '@app/core/models/monitoring.models';
import { BaseApiService } from '@app/core/services/base-api.service';

@Injectable({
  providedIn: 'root'
})
export class ScopeService extends BaseApiService {
  constructor(http: HttpClient) {
    super(http);
  }

  listSubscriptions(): Observable<ApiListResponse<SubscriptionTarget>> {
    return this.get<ApiListResponse<SubscriptionTarget>>('/subscriptions');
  }

  listResourceGroups(subscriptionId?: string): Observable<ApiListResponse<ResourceGroupTarget>> {
    return this.get<ApiListResponse<ResourceGroupTarget>>('/resource-groups', { subscriptionId });
  }

  discoverResourceGroups(subscriptionId: string): Observable<ApiListResponse<AzureResourceGroupDiscoveryItem>> {
    return this.get<ApiListResponse<AzureResourceGroupDiscoveryItem>>('/resource-groups/discover', { subscriptionId });
  }

  createSubscription(payload: {
    subscriptionId: string;
    displayName: string;
    defaultRegion?: string | null;
    resourceGroupIds?: string[];
    checkProfileId?: string | null;
  }): Observable<SubscriptionTarget> {
    return this.post<SubscriptionTarget>('/subscriptions', payload);
  }

  createResourceGroup(payload: {
    subscriptionId: string;
    resourceGroupName: string;
    resourceGroupId: string;
  }): Observable<ResourceGroupTarget> {
    return this.post<ResourceGroupTarget>('/resource-groups', payload);
  }

  listChecks(): Observable<ApiListResponse<CheckDefinition>> {
    return this.get<ApiListResponse<CheckDefinition>>('/checks');
  }

  listProfiles(): Observable<ApiListResponse<CheckProfile>> {
    return this.get<ApiListResponse<CheckProfile>>('/check-profiles');
  }
}
