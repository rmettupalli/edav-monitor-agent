import { HttpClient } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { Observable } from 'rxjs';

import { ApiListResponse } from '@app/core/models/api.models';
import { SuppressionRule } from '@app/core/models/monitoring.models';
import { BaseApiService } from '@app/core/services/base-api.service';

@Injectable({
  providedIn: 'root'
})
export class SuppressionsService extends BaseApiService {
  constructor(http: HttpClient) {
    super(http);
  }

  listSuppressions(): Observable<ApiListResponse<SuppressionRule>> {
    return this.get<ApiListResponse<SuppressionRule>>('/suppressions');
  }

  createSuppression(payload: {
    ruleType: 'suppression' | 'exception';
    checkCode: string;
    reason: string;
    resourceId: string;
    createdBy: string;
  }): Observable<SuppressionRule> {
    return this.post<SuppressionRule>('/suppressions', payload);
  }
}
