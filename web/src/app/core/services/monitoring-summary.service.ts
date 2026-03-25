import { HttpClient } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { map, Observable } from 'rxjs';

import { DashboardSummary, DashboardTrendPoint, InventorySummary } from '@app/core/models/monitoring.models';
import { BaseApiService } from '@app/core/services/base-api.service';

@Injectable({
  providedIn: 'root'
})
export class MonitoringSummaryService extends BaseApiService {
  constructor(http: HttpClient) {
    super(http);
  }

  getSummary(): Observable<DashboardSummary> {
    return this.get<{ data: DashboardSummary }>('/dashboard/summary').pipe(map((response) => response.data));
  }

  getTrends(days = 30): Observable<DashboardTrendPoint[]> {
    return this.get<{ items: DashboardTrendPoint[] }>('/dashboard/trends', { days }).pipe(map((response) => response.items));
  }

  getInventorySummary(): Observable<InventorySummary> {
    return this.get<{ data: InventorySummary }>('/dashboard/inventory-summary').pipe(map((response) => response.data));
  }
}
